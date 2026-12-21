
from backend.app.database.connection import SessionLocal
from investigation.services.investigation_service import run_investigation


def main():
    db = SessionLocal()

    try:
        incident_id = 4

        # Actual Databricks notebook source associated with Incident 4.
        notebook_source = '''
# Databricks notebook source
from pyspark.sql import functions as F
from pyspark.sql.types import *

spark.conf.set("spark.sql.ansi.enabled", "true")

print("Spark version:", spark.version)
print("ANSI mode:", spark.conf.get("spark.sql.ansi.enabled"))
print("RootIQ Spark Log Lab started")

# COMMAND ----------

customers_df = (
    spark.range(0, 1000)
    .withColumnRenamed("id", "customer_id")
    .withColumn(
        "customer_name",
        F.concat(F.lit("Customer-"), F.col("customer_id"))
    )
    .withColumn(
        "region",
        F.when(F.col("customer_id") % 4 == 0, "South")
         .when(F.col("customer_id") % 4 == 1, "North")
         .when(F.col("customer_id") % 4 == 2, "East")
         .otherwise("West")
    )
)

print("Customers generated:", customers_df.count())
display(customers_df.limit(10))

# COMMAND ----------

products_df = (
    spark.range(0, 500)
    .withColumnRenamed("id", "product_id")
    .withColumn(
        "product_name",
        F.concat(F.lit("Product-"), F.col("product_id"))
    )
    .withColumn(
        "unit_price",
        (F.col("product_id") % 200 + 10).cast("double")
    )
)

print("Products generated:", products_df.count())
display(products_df.limit(10))

# COMMAND ----------

orders_df = (
    spark.range(0, 10000)
    .withColumnRenamed("id", "order_id")
    .withColumn(
        "customer_id",
        (F.col("order_id") % 1000).cast("long")
    )
    .withColumn(
        "product_id",
        (F.col("order_id") % 500).cast("long")
    )
    .withColumn(
        "quantity",
        (F.col("order_id") % 5 + 1).cast("int")
    )
    .withColumn(
        "order_date",
        F.date_add(
            F.to_date(F.lit("2026-01-01")),
            (F.col("order_id") % 365).cast("int")
        )
    )
    .withColumn(
        "status",
        F.when(F.col("order_id") % 5 == 0, "CANCELLED")
         .otherwise("COMPLETED")
    )
    .withColumn(
        "amount_raw",
        (
            (F.col("order_id") % 20000) / 100.0 + 5
        ).cast("string")
    )
)

print("Orders generated:", orders_df.count())
display(orders_df.limit(10))

# COMMAND ----------

print("Starting order processing pipeline")

orders_with_amount = orders_df.withColumn(
    "amount",
    F.col("amount_raw").cast("double")
)

joined_df = (
    orders_with_amount
    .join(customers_df, "customer_id")
    .join(products_df, "product_id")
)

summary_df = (
    joined_df
    .filter(F.col("status") == "COMPLETED")
    .groupBy("region")
    .agg(
        F.count("order_id").alias("total_orders"),
        F.sum("amount").alias("total_revenue")
    )
)

display(summary_df)

print("Order processing pipeline completed successfully")

# COMMAND ----------

bad_orders_df = orders_df.withColumn(
    "amount_raw",
    F.when(
        F.col("order_id") % 997 == 0,
        F.lit("NOT_A_NUMBER")
    ).otherwise(F.col("amount_raw"))
)

print("Bad dataset created")
display(
    bad_orders_df
    .filter(F.col("amount_raw") == "NOT_A_NUMBER")
)

# COMMAND ----------

print("Starting second order processing pipeline")

bad_orders_with_amount = bad_orders_df.withColumn(
    "amount",
    F.col("amount_raw").cast("double")
)

failure_result = (
    bad_orders_with_amount
    .groupBy("customer_id")
    .agg(F.sum("amount").alias("total_amount"))
)

failure_result.count()

print("This message should not be reached")

# COMMAND ----------

print("Starting second order processing pipeline")

# Deliberately trigger a Spark error
df = spark.createDataFrame(
    [(101, "Laptop"), (102, "Mobile")],
    ["order_id", "product"]
)

df.select("customer_id").show()

print("This message should not be reached")

# COMMAND ----------
'''

        # DataFrame schemas derived from the notebook transformations.
        dataframe_schema = '''
DataFrame: customers_df
root
 |-- customer_id: long (nullable = false)
 |-- customer_name: string (nullable = true)
 |-- region: string (nullable = true)

DataFrame: products_df
root
 |-- product_id: long (nullable = false)
 |-- product_name: string (nullable = true)
 |-- unit_price: double (nullable = true)

DataFrame: orders_df
root
 |-- order_id: long (nullable = false)
 |-- customer_id: long (nullable = true)
 |-- product_id: long (nullable = true)
 |-- quantity: integer (nullable = true)
 |-- order_date: date (nullable = true)
 |-- status: string (nullable = true)
 |-- amount_raw: string (nullable = true)

DataFrame: df
root
 |-- order_id: long (nullable = true)
 |-- product: string (nullable = true)

Important:
The final DataFrame named df contains only order_id and product.
It does not contain customer_id.
'''

        additional_context = {
            "notebook_source": notebook_source,
            "dataframe_schema": dataframe_schema,
        }

        print("=" * 60)
        print("RootIQ - Enriched LLM Investigation Test")
        print("=" * 60)
        print(f"Incident ID: {incident_id}")
        print("Additional context: Supplied")
        print("  - Complete notebook source")
        print("  - DataFrame schemas")

        investigation = run_investigation(
            db=db,
            incident_id=incident_id,
            additional_context=additional_context,
        )

        print("\nInvestigation completed")
        print("-" * 60)
        print(f"Investigation ID : {investigation.id}")
        print(f"Incident ID      : {investigation.incident_id}")
        print(f"Provider         : {investigation.model_provider}")
        print(f"Model            : {investigation.model_name}")
        print(f"Prompt Version   : {investigation.prompt_version}")
        print(f"Status           : {investigation.investigation_status}")

        print("\nInvestigation Result:")
        print("-" * 60)

        result = investigation.result

        print(f"\nTitle: {result['incident_summary']['title']}")

        print("\nRoot Cause:")
        print(result["root_cause"]["explanation"])

        print(f"\nConfidence: {result['root_cause']['confidence']}")

        print("\nFindings:")
        for index, finding in enumerate(result["findings"], start=1):
            print(f"\n{index}. {finding['fact']}")
            print(f"   Evidence: {finding['evidence_reference']}")
            print(f"   Significance: {finding['significance']}")

        print("\nAlternative Hypotheses:")
        for hypothesis in result["alternative_hypotheses"]:
            print(f"\n- {hypothesis['title']}")
            print(f"  {hypothesis['explanation']}")
            print(f"  Confidence: {hypothesis['confidence']}")

        print("\nRecommended Resolution:")
        print(result["recommended_resolution"]["narrative"])

        for action in result["recommended_resolution"]["actions"]:
            print(f"\nAction {action['step']}: {action['title']}")
            for instruction in action["instructions"]:
                print(f"  - {instruction}")

        print("\nCode Analysis:")
        code_analysis = result["code_analysis"]
        print(f"Status: {code_analysis['status']}")
        print(f"Affected files: {code_analysis['affected_files']}")

        print("\nInvestigation Limitations:")
        limitations = result["limitations"]

        print(f"Available information: {limitations['available_information']}")
        print(f"Missing information: {limitations['missing_information']}")
        print(f"Uncertainties: {limitations['uncertainties']}")

        print("\n" + "=" * 60)
        print("Enriched investigation test completed successfully.")
        print("=" * 60)

    except Exception as exc:
        print("\nInvestigation test failed.")
        print(f"Error: {type(exc).__name__}: {exc}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
