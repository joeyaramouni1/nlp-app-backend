resource "aws_alb" "nlp_alb_be" {
  name               = "app-nlp-alb-be"
  load_balancer_type = "application"
  subnets = [aws_subnet.nlp_sn1_be.id, aws_subnet.nlp_sn2_be.id]
  security_groups = [aws_security_group.nlp_lb_sg_be.id]
}

resource "aws_security_group" "nlp_lb_sg_be" {
  vpc_id = aws_vpc.nlp_vpc_be.id
  name = "app-nlp-lb-sg-be"
  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_lb_target_group" "nlp_lb_tg_be" {
  name        = "app-nlp-lb-tg-be"
  port        = 8000
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = aws_vpc.nlp_vpc_be.id
  health_check {
    path               = "/api/health"
    protocol           = "HTTP"
    matcher            = "200"
    interval           = 30
    timeout            = 5
    healthy_threshold  = 2
    unhealthy_threshold = 2
  }

}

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
  certificate_arn   = "arn:aws:acm:us-east-1:473233792149:certificate/90d5fa1a-edca-4006-bc41-43e7b7dd1886"
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.nlp_lb_tg_be.arn
  }
}