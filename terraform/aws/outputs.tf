# Claude Partner Accelerator - AWS Infrastructure Outputs

output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main.id
}

output "public_subnet_ids" {
  description = "Public subnet IDs"
  value       = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  description = "Private subnet IDs"
  value       = aws_subnet.private[*].id
}

output "alb_dns_name" {
  description = "Application Load Balancer DNS name"
  value       = aws_lb.main.dns_name
}

output "alb_url" {
  description = "Application Load Balancer URL"
  value       = "http://${aws_lb.main.dns_name}"
}

output "api_url" {
  description = "API endpoint URL"
  value       = "http://${aws_lb.main.dns_name}/v1"
}

output "dashboard_url" {
  description = "Dashboard URL"
  value       = "http://${aws_lb.main.dns_name}/dashboard"
}

output "ecr_api_repository_url" {
  description = "ECR repository URL for API"
  value       = aws_ecr_repository.api.repository_url
}

output "ecr_dashboard_repository_url" {
  description = "ECR repository URL for Dashboard"
  value       = aws_ecr_repository.dashboard.repository_url
}

output "ecs_cluster_name" {
  description = "ECS cluster name"
  value       = aws_ecs_cluster.main.name
}

output "ecs_cluster_arn" {
  description = "ECS cluster ARN"
  value       = aws_ecs_cluster.main.arn
}

output "rds_endpoint" {
  description = "RDS endpoint"
  value       = aws_db_instance.main.endpoint
}

output "rds_database_name" {
  description = "RDS database name"
  value       = aws_db_instance.main.db_name
}

output "cloudwatch_log_groups" {
  description = "CloudWatch log group names"
  value = {
    api       = aws_cloudwatch_log_group.api.name
    dashboard = aws_cloudwatch_log_group.dashboard.name
  }
}

output "secrets_arns" {
  description = "Secrets Manager ARNs"
  value = {
    anthropic_api_key = aws_secretsmanager_secret.anthropic_api_key.arn
    db_password       = aws_secretsmanager_secret.db_password.arn
  }
  sensitive = true
}

# Deployment commands
output "deployment_commands" {
  description = "Commands to deploy application"
  value       = <<-EOT
    # Build and push API image
    aws ecr get-login-password --region ${var.aws_region} | docker login --username AWS --password-stdin ${aws_ecr_repository.api.repository_url}
    docker build -t ${aws_ecr_repository.api.repository_url}:latest -f Dockerfile .
    docker push ${aws_ecr_repository.api.repository_url}:latest

    # Build and push Dashboard image
    docker build -t ${aws_ecr_repository.dashboard.repository_url}:latest -f Dockerfile.dashboard .
    docker push ${aws_ecr_repository.dashboard.repository_url}:latest

    # Force new deployment
    aws ecs update-service --cluster ${aws_ecs_cluster.main.name} --service ${aws_ecs_service.api.name} --force-new-deployment
    aws ecs update-service --cluster ${aws_ecs_cluster.main.name} --service ${aws_ecs_service.dashboard.name} --force-new-deployment
  EOT
}
