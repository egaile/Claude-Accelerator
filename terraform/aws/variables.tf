# Claude Partner Accelerator - AWS Infrastructure Variables

variable "project_name" {
  description = "Project name used for resource naming"
  type        = string
  default     = "claude-partner-accelerator"
}

variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-east-1"
}

# Networking
variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "availability_zones" {
  description = "Availability zones to use"
  type        = list(string)
  default     = ["us-east-1a", "us-east-1b"]
}

# ECS Configuration
variable "api_cpu" {
  description = "CPU units for API container"
  type        = number
  default     = 256
}

variable "api_memory" {
  description = "Memory (MB) for API container"
  type        = number
  default     = 512
}

variable "api_desired_count" {
  description = "Desired number of API tasks"
  type        = number
  default     = 1
}

variable "dashboard_cpu" {
  description = "CPU units for Dashboard container"
  type        = number
  default     = 256
}

variable "dashboard_memory" {
  description = "Memory (MB) for Dashboard container"
  type        = number
  default     = 512
}

variable "dashboard_desired_count" {
  description = "Desired number of Dashboard tasks"
  type        = number
  default     = 1
}

# Database
variable "db_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.t3.micro"
}

variable "db_allocated_storage" {
  description = "Allocated storage for RDS (GB)"
  type        = number
  default     = 20
}

variable "db_name" {
  description = "Database name"
  type        = string
  default     = "accelerator"
}

variable "db_username" {
  description = "Database master username"
  type        = string
  default     = "cpa_admin"
}

variable "db_multi_az" {
  description = "Enable Multi-AZ for RDS"
  type        = bool
  default     = false
}

# Application
variable "anthropic_api_key" {
  description = "Anthropic API key"
  type        = string
  sensitive   = true
}

variable "enable_bedrock" {
  description = "Enable AWS Bedrock integration"
  type        = bool
  default     = false
}

# Scaling
variable "api_min_capacity" {
  description = "Minimum API task count for autoscaling"
  type        = number
  default     = 1
}

variable "api_max_capacity" {
  description = "Maximum API task count for autoscaling"
  type        = number
  default     = 4
}

variable "api_target_cpu_utilization" {
  description = "Target CPU utilization for autoscaling"
  type        = number
  default     = 70
}

# Tags
variable "tags" {
  description = "Additional tags for all resources"
  type        = map(string)
  default     = {}
}
