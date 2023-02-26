resource "aws_ecs_service" "nlp_service_be" {
  name = "app-nlp-service-be"
  cluster                = aws_ecs_cluster.nlp_cluster_be.arn
  launch_type            = "FARGATE"
  desired_count                      = 1
  task_definition                    = aws_ecs_task_definition.nlp_td_be.arn
  # health_check_grace_period_seconds = 10000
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


