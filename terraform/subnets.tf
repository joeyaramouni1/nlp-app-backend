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