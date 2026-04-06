# AI Usage Documentation - Airflow POC

## Where AI Was Used

### Airflow DAG

| Component | AI Tool | Prompt | Refinement |
|-----------|---------|--------|-------------|
| DAG structure | Claude | "Create Airflow DAG to read CSV from S3, transform with pandas, write to S3" | Added error handling, retries |
| Task dependencies | Claude | "Set up task dependencies for ETL pipeline" | None needed |
| Data transformation | Claude | "Add data cleaning: drop NA, trim strings, parse dates" | Minor - added processed_at timestamp |

### Terraform

| Component | AI Tool | Prompt | Refinement |
|-----------|---------|--------|-------------|
| VPC setup | Claude | "AWS VPC for Airflow EC2" | Minor - added tags |
| EC2 instance | Claude | "EC2 t3.medium for Airflow with user data" | Added security groups manually |
| S3 bucket | Claude | "S3 bucket for ETL data" | Added versioning manually |
| IAM role | Claude | "IAM role for Airflow to access S3" | Manually wrote policy for least privilege |

### CI/CD Pipeline

| Component | AI Tool | Prompt | Refinement |
|-----------|---------|--------|-------------|
| GitLab CI | Claude | "GitLab CI for Airflow: lint, test, deploy stages" | Added manual approval for prod |
| Test jobs | Claude | "pytest for Airflow DAG" | Added mock patching |

### Tests

- Initial test structure from AI
- Added more comprehensive edge case testing manually

## Prompts Used

```prompt
"Create an Apache Airflow DAG that:
1. Downloads a CSV file from S3
2. Cleans the data (drop NA, trim strings, parse dates)
3. Adds a processed_at timestamp
4. Uploads the result to S3
5. Validates the output has rows
Use PythonOperator and S3 operators"
```

```prompt
"Write Terraform for:
- VPC with public subnet
- EC2 t3.medium for Airflow
- Security group allowing 8080 (Airflow web UI) and 22
- S3 bucket for data
- IAM role with S3 read/write permissions"
```

```prompt
"GitLab CI pipeline with:
- Lint stage: python compile check
- Test stage: pytest with mocking
- Deploy staging on develop branch
- Deploy production on main branch with manual approval"
```

## Manual Refinements

- Added 3 retries with 5-minute delay to DAG
- Added email notifications on failure
- Security group restricts SSH to limited CIDRs
- S3 bucket versioning enabled
- IAM policy follows least privilege
- Production deployment requires manual approval
