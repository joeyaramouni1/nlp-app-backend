resource "aws_ecs_cluster" "nlp_cluster_be" {
  name = "app-nlp-cluster-be"
}

resource "aws_ecs_service" "nlp_service_be" {
  name = "app-nlp-service-be"
  cluster                = aws_ecs_cluster.nlp_cluster_be.arn
  launch_type            = "FARGATE"
  desired_count                      = 1
  task_definition                    = aws_ecs_task_definition.nlp_td_be.arn
  load_balancer {
    target_group_arn = aws_lb_target_group.nlp_lb_tg_be.id
    container_name   = aws_ecs_task_definition.nlp_td_be.family
    container_port   = 8000
  }

  network_configuration {
    assign_public_ip = true
    security_groups  = [aws_security_group.nlp_service_sg_be.id]
    subnets          = [aws_subnet.nlp_sn1_be.id, aws_subnet.nlp_sn2_be.id]
  }
}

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
