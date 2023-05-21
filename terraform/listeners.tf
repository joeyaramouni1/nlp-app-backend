resource "aws_lb_listener" "nlp_lb_listener_http_be" {
  load_balancer_arn = aws_alb.nlp_alb_be.arn
  port              = "8000"
  protocol          = "HTTP"
  default_action {
    type             = "redirect"
    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }
}

resource "aws_lb_listener" "nlp_lb_listener_https_be" {
  load_balancer_arn = aws_alb.nlp_alb_be.arn
  port              = "443"
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-2016-08"
  certificate_arn   = "arn:aws:acm:us-east-1:687701412464:certificate/76b4d47c-27c2-4839-99a7-5c9f557938a7"
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.nlp_lb_tg_be.arn
  }
}
