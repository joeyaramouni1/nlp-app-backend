resource "aws_alb" "nlp_alb_be" {
  name               = "app-nlp-alb-be"
  load_balancer_type = "application"
  subnets = [aws_subnet.nlp_sn1_be.id, aws_subnet.nlp_sn2_be.id]
  security_groups = [aws_security_group.nlp_lb_sg_be.id]
}
