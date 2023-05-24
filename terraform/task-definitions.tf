resource "aws_ecs_task_definition" "nlp_td_be" {
  container_definitions = jsonencode([
    {
      name         = "app-nlp-be"
      image        = aws_ecr_repository.nlp_repo_be.repository_url
      cpu          = 512
      memory       = 1024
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
        # env
        { name = "APP_ENV", value = var.APP_ENV },
        # rds
        { name = "RDS_USERNAME", value = var.RDS_USERNAME },
        { name = "RDS_PASSWORD", value = var.RDS_PASSWORD },
        { name = "RDS_ENDPOINT", value = var.RDS_ENDPOINT },
        { name = "RDS_PORT", value = var.RDS_PORT },
        { name = "RDS_DB_NAME", value = var.RDS_DB_NAME },
        # origins
        { name = "ALLOWED_ORIGINS", value = var.ALLOWED_ORIGINS },
        # jwt
        { name = "JWT_SECRET_KEY", value = var.JWT_SECRET_KEY },
        { name = "JWT_ALGORITHM", value = var.JWT_ALGORITHM },
        # cookie
        { name = "COOKIE_KEY", value = var.COOKIE_KEY },
        { name = "COOKIE_SAME_SITE", value = var.COOKIE_SAME_SITE },
        { name = "COOKIE_HTTPONLY", value = var.COOKIE_HTTPONLY },
        { name = "COOKIE_SECURE", value = var.COOKIE_SECURE },
        # openai
        { name = "OPENAI_API_KEY", value = var.OPENAI_API_KEY },
        # rollbar
        { name = "ROLLBAR_TOKEN", value = var.ROLLBAR_TOKEN },
      ]
    }
  ])
  family                   = "app-nlp-be"
  requires_compatibilities = ["FARGATE"]
  ephemeral_storage {
    size_in_gib = 21
  }

  cpu                = "512"
  memory             = "1024"
  network_mode       = "awsvpc"
  task_role_arn      = "arn:aws:iam::687701412464:role/ecsTaskExecutionRole"
  execution_role_arn = "arn:aws:iam::687701412464:role/ecsTaskExecutionRole"
}
