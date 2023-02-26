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