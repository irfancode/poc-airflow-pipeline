terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_vpc" "airflow" {
  cidr_block           = "10.1.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true
  tags = {
    Name = "airflow-vpc"
  }
}

resource "aws_subnet" "airflow" {
  count             = 2
  vpc_id            = aws_vpc.airflow.id
  cidr_block        = cidrsubnet("10.1.0.0/16", 8, count.index)
  availability_zone = data.aws_availability_zones.available.names[count.index]
  tags = {
    Name = "airflow-subnet-${count.index}"
  }
}

resource "aws_security_group" "airflow" {
  name        = "airflow-sg"
  description = "Security group for Airflow server"
  vpc_id      = aws_vpc.airflow.id
  
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  ingress {
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "airflow" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = var.instance_type
  subnet_id     = aws_subnet.airflow[0].id
  
  vpc_security_group_ids = [aws_security_group.airflow.id]
  
  user_data = <<-EOF
              #!/bin/bash
              apt-get update
              apt-get install -y python3-pip python3-venv git
              pip3 install apache-airflow apache-airflow-providers-amazon
              airflow db init
              EOF
  
  tags = {
    Name = "airflow-server"
  }
}

resource "aws_s3_bucket" "data" {
  bucket = "ai-etl-data-${data.aws_caller_identity.current.account_id}"
  tags = {
    Name = "etl-data-bucket"
  }
}

resource "aws_s3_bucket_versioning" "data" {
  bucket = aws_s3_bucket.data.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_iam_role" "airflow_role" {
  name = "airflow-s3-role"
  
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
    }]
  })
}

resource "aws_iam_role_policy" "s3_access" {
  name = "airflow-s3-policy"
  role = aws_iam_role.airflow_role.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket"
      ]
      Resource = [
        aws_s3_bucket.data.arn,
        "${aws_s3_bucket.data.arn}/*"
      ]
    }]
  })
}

data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_caller_identity" "current" {}

output "airflow_server_ip" {
  value = aws_instance.airflow.public_ip
}

output "s3_bucket_name" {
  value = aws_s3_bucket.data.id
}
