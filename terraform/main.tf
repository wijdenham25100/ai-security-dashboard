terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "eu-central-1"
}

# S3 Bucket für das Dashboard
resource "aws_s3_bucket" "dashboard" {
  bucket = "ai-security-dashboard-2026"
}

resource "aws_s3_bucket_website_configuration" "dashboard" {
  bucket = aws_s3_bucket.dashboard.id
  index_document {
    suffix = "index.html"
  }
}

# IAM Role für Lambda
resource "aws_iam_role" "lambda_role" {
  name = "ai-dashboard-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

# Lambda Funktion
resource "aws_lambda_function" "dashboard" {
  filename      = "lambda.zip"
  function_name = "ai-security-dashboard"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"
  timeout       = 30

  environment {
    variables = {
      BUCKET_NAME = aws_s3_bucket.dashboard.bucket
      REGION      = "eu-central-1"
    }
  }
}

# EventBridge — täglich um 08:00 Uhr
resource "aws_cloudwatch_event_rule" "daily" {
  name                = "ai-dashboard-daily"
  schedule_expression = "cron(0 8 * * ? *)"
}

resource "aws_cloudwatch_event_target" "lambda" {
  rule      = aws_cloudwatch_event_rule.daily.name
  target_id = "ai-dashboard"
  arn       = aws_lambda_function.dashboard.arn
}

# Secrets Manager
resource "aws_secretsmanager_secret" "openai" {
  name = "ai-dashboard/openai-key"
}
