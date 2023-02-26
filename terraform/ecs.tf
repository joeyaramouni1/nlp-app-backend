resource "aws_ecs_task_definition" "nlp_td_be" {
  container_definitions = jsonencode([
    {
      name         = "app-nlp-be"
      image        = aws_ecr_repository.nlp_repo_be.repository_url
      cpu          = 1024
      memory       = 8192
      essential    = true
      portMappings = [
        {
          containerPort = 8000
          hostPort      = 8000
        }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options   = {
          "awslogs-create-group": "true",
          "awslogs-group"  = "app-nlp-log-be"
          "awslogs-region" = "us-east-1"
          "awslogs-stream-prefix" = "app-nlp-log-be"
        }
      }
      environment = [
        { name = "USE_RDS", value = var.USE_RDS },
        { name = "RDS_USERNAME", value = var.RDS_USERNAME },
        { name = "RDS_PASSWORD", value = var.RDS_PASSWORD },
        { name = "RDS_ENDPOINT", value = var.RDS_ENDPOINT },
      ]
      command = [
        "sh",
        "-c",
        "uvicorn main:app --host=0.0.0.0 --reload & locust -f test/load_tests/answer.py --host=http://localhost:8000"
      ]
    }
  ])
  family                   = "app-nlp-be"
  requires_compatibilities = ["FARGATE"]
  ephemeral_storage {
    size_in_gib = 30
  }

  cpu                = "1024"
  memory             = "8192"
  network_mode       = "awsvpc"
  task_role_arn      = "arn:aws:iam::473233792149:role/ecsTaskExecutionRole"
  execution_role_arn = "arn:aws:iam::473233792149:role/ecsTaskExecutionRole"
}
