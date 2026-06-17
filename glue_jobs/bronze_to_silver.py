"""
AWS Glue Job: Bronze → Silver
Reads raw CSV from bronze layer, cleans and deduplicates, writes Parquet to silver.
"""
import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql.functions import col, trim, upper, to_date

args = getResolvedOptions(sys.argv, ['JOB_NAME'])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

BUCKET = "s3://dea-lake-insurance"

# --- CLAIMS ---
claims = spark.read.option("header", True).csv(f"{BUCKET}/bronze/claims/")
claims = claims.dropDuplicates(["claim_id"])
claims = claims.filter(col("claim_id").isNotNull() & (col("claim_id") != ""))

claims_clean = claims.select(
    trim(col("claim_id")).alias("claim_id"),
    trim(col("policy_id")).alias("policy_id"),
    to_date(trim(col("claim_date")), "yyyy-MM-dd").alias("claim_date"),
    trim(col("claim_type")).alias("claim_type"),
    col("claim_amount").cast("double"),
    col("settled_amount").cast("double"),
    trim(col("status")).alias("status"),
    trim(col("assessor_id")).alias("assessor_id"),
    upper(trim(col("fraud_flag"))).alias("fraud_flag"),
    trim(col("incident_postcode")).alias("incident_postcode"),
    col("witness_count").cast("int")
)

claims_clean = claims_clean.filter(
    (col("claim_amount") > 0) | col("claim_amount").isNull()
).filter(
    (col("claim_date") <= "2026-12-31") | col("claim_date").isNull()
)

claims_clean.write.mode("overwrite").parquet(f"{BUCKET}/silver/claims/")

# --- POLICIES ---
policies = spark.read.option("header", True).csv(f"{BUCKET}/bronze/policies/")
policies = policies.dropDuplicates(["policy_id"])
policies = policies.filter(col("policy_id").isNotNull() & (col("policy_id") != ""))

policies_clean = policies.select(
    trim(col("policy_id")).alias("policy_id"),
    trim(col("customer_id")).alias("customer_id"),
    trim(col("vehicle_make")).alias("vehicle_make"),
    trim(col("vehicle_model")).alias("vehicle_model"),
    col("vehicle_year").cast("int"),
    trim(col("fuel_type")).alias("fuel_type"),
    trim(col("cover_type")).alias("cover_type"),
    col("annual_premium").cast("double"),
    to_date(trim(col("start_date")), "yyyy-MM-dd").alias("start_date"),
    to_date(trim(col("end_date")), "yyyy-MM-dd").alias("end_date"),
    trim(col("broker")).alias("broker")
)

policies_clean.write.mode("overwrite").parquet(f"{BUCKET}/silver/policies/")

# --- CUSTOMERS ---
customers = spark.read.option("header", True).csv(f"{BUCKET}/bronze/customers/")
customers = customers.dropDuplicates(["customer_id"])
customers = customers.filter(col("customer_id").isNotNull() & (col("customer_id") != ""))

customers_clean = customers.select(
    trim(col("customer_id")).alias("customer_id"),
    trim(col("first_name")).alias("first_name"),
    trim(col("last_name")).alias("last_name"),
    to_date(trim(col("date_of_birth")), "yyyy-MM-dd").alias("date_of_birth"),
    trim(col("city")).alias("city"),
    trim(col("postcode")).alias("postcode"),
    trim(col("email")).alias("email"),
    col("licence_years").cast("int"),
    col("ncd_years").cast("int")
)

customers_clean.write.mode("overwrite").parquet(f"{BUCKET}/silver/customers/")

job.commit()
