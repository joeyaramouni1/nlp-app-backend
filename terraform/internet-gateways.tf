resource "aws_internet_gateway" "nlp_gw_be" {
  vpc_id = aws_vpc.nlp_vpc_be.id
}