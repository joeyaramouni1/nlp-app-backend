resource "aws_vpc" "nlp_vpc_be" {
  cidr_block           = "10.1.0.0/16"
  instance_tenancy     = "default"
  enable_dns_hostnames = true
}

resource "aws_subnet" "nlp_sn1_be" {
  cidr_block              = "10.1.1.0/24"
  vpc_id                  = aws_vpc.nlp_vpc_be.id
  availability_zone       = "us-east-1a"
  map_public_ip_on_launch = true
}

resource "aws_subnet" "nlp_sn2_be" {
  cidr_block              = "10.1.2.0/24"
  vpc_id                  = aws_vpc.nlp_vpc_be.id
  availability_zone       = "us-east-1b"
  map_public_ip_on_launch = true
}

resource "aws_security_group" "nlp_service_sg_be" {
  vpc_id = aws_vpc.nlp_vpc_be.id
  name = "app-nlp-service-sg-be"
  ingress {
    from_port = 0
    to_port   = 0
    protocol  = "-1"
    security_groups = [aws_security_group.nlp_lb_sg_be.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_internet_gateway" "nlp_gw_be" {
  vpc_id = aws_vpc.nlp_vpc_be.id
}

resource "aws_route_table" "nlp_rt_be" {
  vpc_id = aws_vpc.nlp_vpc_be.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.nlp_gw_be.id
  }

  route {
    ipv6_cidr_block = "::/0"
    gateway_id      = aws_internet_gateway.nlp_gw_be.id
  }
}

resource "aws_route_table_association" "nlp_route1_be" {
  route_table_id = aws_route_table.nlp_rt_be.id
  subnet_id      = aws_subnet.nlp_sn1_be.id
}

resource "aws_route_table_association" "nlp_route2_be" {
  route_table_id = aws_route_table.nlp_rt_be.id
  subnet_id      = aws_subnet.nlp_sn2_be.id
}
