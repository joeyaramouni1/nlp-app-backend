resource "aws_lb_target_group" "nlp_lb_tg_be" {
  name        = "app-nlp-lb-tg-be"
  port        = 8000
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = aws_vpc.nlp_vpc_be.id
  health_check {
    path               = "/health"
    protocol           = "HTTP"
    matcher            = "200"
    interval           = 30
    timeout            = 5
    healthy_threshold  = 2
    unhealthy_threshold = 2
  }
}
