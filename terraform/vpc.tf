resource "aws_vpc" "nlp_vpc_be" {
  cidr_block           = "10.1.0.0/16"
  instance_tenancy     = "default"
  enable_dns_hostnames = true
}
