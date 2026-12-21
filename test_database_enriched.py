
import json
import logging
import time

from backend.app.database.connection import SessionLocal
from backend.app.schemas.investigation_result import InvestigationResult

from investigation.services.investigation_input_service import (
    get_investigation_input,
)
from investigation.prompts.registry import (
    ACTIVE_PROMPT_VERSION,
    get_investigation_prompt,
)
from investigation.llm.key_manager import get_key_manager

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from backend.app.core.config import settings


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)

INCIDENT_ID = 3
TIMEOUT_SECONDS = 120


# --------------------------------------------------
# 1. Additional notebook context for Incident 3
# --------------------------------------------------

notebook_source = """
from pyspark.sql.functions import col

print("ROOTIQ_TEST_02_CAST_FAILURE_STARTED")

orders = [
    (1001, "Asha", "2", 249.50),
    (1002, "Rahul", "three", 399.00),
    (1003, "Meera", "1", 149.00),
    (1004, "John", "4", 599.00)
]

columns = ["order_id", "customer_name", "quantity", "amount"]

orders_df = spark.createDataFrame(orders, columns)

print("Attempting to convert quantity into integer")

result_df = orders_df.withColumn(
    "quantity_int",
    col("quantity").cast("int")
)

result_df.show()
"""

# Expected schema based on the supplied Python records.
# Verify against orders_df.printSchema() in Databricks
# if you need to provide the exact runtime schema.

dataframe_schema = """
root
 |-- order_id: long (nullable = true)
 |-- customer_name: string (nullable = true)
 |-- quantity: string (nullable = true)
 |-- amount: double (nullable = true)
"""


# --------------------------------------------------
# 2. Retrieve actual database investigation input
# --------------------------------------------------

def get_enriched_payload():

    db = SessionLocal()

    try:
        investigation_input = get_investigation_input(
            db=db,
            incident_id=INCIDENT_ID,
        )

        logger.info(
            "Database input retrieved successfully | Incident: %s",
            INCIDENT_ID,
        )

        logger.info(
            "Evidence records retrieved: %s",
            len(investigation_input.evidence),
        )

        additional_context = {
            "notebook_source": notebook_source,
            "dataframe_schema": dataframe_schema,
        }

        return {
            "investigation_input": investigation_input.model_dump(
                mode="json"
            ),
            "additional_context": additional_context,
        }

    finally:
        db.close()


# --------------------------------------------------
# 3. Gemini primary provider with key rotation
# --------------------------------------------------

def run_gemini(messages):

    key_manager = get_key_manager("gemini")

    model_name = settings.GEMINI_MODEL or "gemini-3.8-flash"

    total_attempts = key_manager.key_count

    last_error = None

    logger.info(
        "Starting Gemini | Model: %s | Maximum attempts: %s",
        model_name,
        total_attempts,
    )

    for attempt in range(total_attempts):

        try:
            api_key = key_manager.get_next_key()

            logger.info(
                "Gemini attempt %s/%s",
                attempt + 1,
                total_attempts,
            )

            model = ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=api_key,
                thinking_level="medium",
                timeout=TIMEOUT_SECONDS,
                max_retries=1,
            )

            structured_model = model.with_structured_output(
                InvestigationResult,
                method="json_mode",
            )

            start = time.perf_counter()

            response = structured_model.invoke(messages)

            logger.info(
                "Gemini response received in %.2fs",
                time.perf_counter() - start,
            )

            return InvestigationResult.model_validate(response)

        except RuntimeError as exc:
            # No available keys, for example, all keys are cooling down.
            logger.warning("Gemini key unavailable: %s", exc)
            last_error = exc
            break

        except Exception as exc:

            last_error = exc

            # Reuse the retryability rules from your existing provider.
            from investigation.llm.providers.gemini import GeminiProvider

            if GeminiProvider._is_retryable_error(exc):
                key_manager.mark_key_unavailable(api_key)

                logger.warning(
                    "Gemini attempt failed; key placed in cooldown | "
                    "Error: %s",
                    type(exc).__name__,
                )

                continue

            logger.exception(
                "Gemini encountered a non-retryable error."
            )
            break

    raise RuntimeError(
        f"Gemini investigation failed: {last_error}"
    )


# --------------------------------------------------
# 4. Groq fallback provider
# --------------------------------------------------

def run_groq(messages):

    key_manager = get_key_manager("groq")

    api_key = key_manager.get_next_key()

    model_name = settings.GROQ_MODEL or "openai/gpt-oss-120b"

    logger.info(
        "Starting Groq fallback | Model: %s",
        model_name,
    )

    model = ChatGroq(
        model=model_name,
        api_key=api_key,
        temperature=0,
        timeout=TIMEOUT_SECONDS,
        max_retries=0,
    )
    
    groq_messages = [
        (
            "system",
            get_investigation_prompt(ACTIVE_PROMPT_VERSION)
            + "\n\nReturn the complete investigation as a valid JSON object. "
            "Follow the required InvestigationResult schema exactly."
        ),
        messages[1],
    ]

    structured_model = model.with_structured_output(
        InvestigationResult,
        method="json_mode",
    )

    start = time.perf_counter()

    response = structured_model.invoke(messages)

    logger.info(
        "Groq response received in %.2fs",
        time.perf_counter() - start,
    )

    return InvestigationResult.model_validate(response)


# --------------------------------------------------
# 5. Run enriched investigation
# --------------------------------------------------

def main():

    total_start = time.perf_counter()

    logger.info(
        "Starting enriched investigation | Incident: %s",
        INCIDENT_ID,
    )

    payload = get_enriched_payload()

    messages = [
        (
            "system",
            get_investigation_prompt(ACTIVE_PROMPT_VERSION),
        ),
        (
            "human",
            json.dumps(payload, indent=2),
        ),
    ]

    logger.info(
        "Enriched request prepared | Prompt version: %s",
        ACTIVE_PROMPT_VERSION,
    )

    try:
        result = run_gemini(messages)

        logger.info("Investigation completed using Gemini.")

    except Exception as gemini_error:

        logger.warning(
            "Gemini failed. Switching to Groq | Error: %s",
            type(gemini_error).__name__,
        )

        result = run_groq(messages)

        logger.info("Investigation completed using Groq.")

    print("\n" + "=" * 70)
    print("ENRICHED INVESTIGATION RESULT")
    print("=" * 70)

    print(
        result.model_dump_json(indent=2)
    )

    print("=" * 70)

    logger.info(
        "Enriched investigation completed | Total time: %.2fs",
        time.perf_counter() - total_start,
    )


if __name__ == "__main__":
    main()
