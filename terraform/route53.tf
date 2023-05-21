resource "aws_route53_record" "nlp_route53_record_a_be" {
  zone_id = "Z00445592HTB2V55J8J6E"
  name    = "api.summarq.com"
  type    = "A"
  alias {
    name                   = aws_alb.nlp_alb_be.dns_name
    zone_id                = aws_alb.nlp_alb_be.zone_id
    evaluate_target_health = true
  }
}
