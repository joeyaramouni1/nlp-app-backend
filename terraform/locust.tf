# resource "aws_ecs_service" "nlp_service_locust_be" {
#   name = "app-nlp-service-locust-be"
#   cluster                = aws_ecs_cluster.nlp_cluster_be.arn
#   launch_type            = "FARGATE"
#   desired_count                      = 1
#   task_definition                    = aws_ecs_task_definition.nlp_td_locust_be.arn

#   network_configuration {
#     assign_public_ip = true
#     security_groups  = [aws_security_group.nlp_service_sg_locust_be.id]
#     subnets          = [aws_subnet.nlp_sn1_be.id, aws_subnet.nlp_sn2_be.id]
#   }
# }

# resource "aws_ecs_task_definition" "nlp_td_locust_be" {
#   container_definitions = jsonencode([
#     {
#       name         = "app-nlp-locust-be"
#       image        = aws_ecr_repository.nlp_repo_be.repository_url
#       cpu          = 1024
#       memory       = 8192
#       essential    = true
#       portMappings = [
#         {
#           containerPort = 8089
#           hostPort      = 8089
#         }
#       ]
#       logConfiguration = {
#         logDriver = "awslogs"
#         options   = {
#           "awslogs-create-group": "true",
#           "awslogs-group"  = "app-nlp-log-locust-be"
#           "awslogs-region" = "us-east-1"
#           "awslogs-stream-prefix" = "app-nlp-log-locust-be"
#         }
#       }
#       command = [
#         "sh",
#         "-c",
#         "locust -f test/load_tests/answer.py --host=https://api.summarq.com"
#       ]
#     }
#   ])
#   family                   = "app-nlp-locust-be"
#   requires_compatibilities = ["FARGATE"]

#   cpu                = "1024"
#   memory             = "8192"
#   network_mode       = "awsvpc"
#   task_role_arn      = "arn:aws:iam::473233792149:role/ecsTaskExecutionRole"
#   execution_role_arn = "arn:aws:iam::473233792149:role/ecsTaskExecutionRole"
# }

# resource "aws_security_group" "nlp_service_sg_locust_be" {
#   vpc_id = aws_vpc.nlp_vpc_be.id
#   name = "app-nlp-service-sg-locust-be"
#   ingress {
#     from_port = 0
#     to_port   = 0
#     protocol  = "-1"
#     cidr_blocks = ["0.0.0.0/0"]
#   }

#   egress {
#     from_port   = 0
#     to_port     = 0
#     protocol    = "-1"
#     cidr_blocks = ["0.0.0.0/0"]
#   }
# }