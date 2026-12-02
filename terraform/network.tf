locals {
  private_subnets = {
    private_a = {
      cidr = "172.31.96.0/24"
      az   = "us-east-1a"
    }

    private_b = {
      cidr = "172.31.97.0/24"
      az   = "us-east-1b"
    }
  }
}

resource "aws_subnet" "private" {
  for_each = local.private_subnets

  vpc_id                  = data.aws_vpc.project.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-${each.key}"
    Tier = "private"
  }
}

resource "aws_route_table" "private" {
  for_each = local.private_subnets

  vpc_id = data.aws_vpc.project.id

  tags = {
    Name = "${var.project_name}-${each.key}-rt"
    Tier = "private"
  }
}

resource "aws_route_table_association" "private" {
  for_each = local.private_subnets

  subnet_id      = aws_subnet.private[each.key].id
  route_table_id = aws_route_table.private[each.key].id
}
