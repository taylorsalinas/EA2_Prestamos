resource "aws_api_gateway_rest_api" "api" {
  name = "ea2-prestamos"
}

# Rutas: /health, /prestamos y /prestamos/{id}
resource "aws_api_gateway_resource" "health" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_rest_api.api.root_resource_id
  path_part   = "health"
}

resource "aws_api_gateway_resource" "prestamos" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_rest_api.api.root_resource_id
  path_part   = "prestamos"
}

resource "aws_api_gateway_resource" "prestamo" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.prestamos.id
  path_part   = "{id}"
}

locals {
  routes = {
    health = { method = "GET", resource_id = aws_api_gateway_resource.health.id }
    create = { method = "POST", resource_id = aws_api_gateway_resource.prestamos.id }
    read   = { method = "GET", resource_id = aws_api_gateway_resource.prestamo.id }
  }
}

resource "aws_api_gateway_method" "route" {
  for_each      = local.routes
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = each.value.resource_id
  http_method   = each.value.method
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "route" {
  for_each    = local.routes
  rest_api_id = aws_api_gateway_rest_api.api.id
  resource_id = each.value.resource_id
  http_method = aws_api_gateway_method.route[each.key].http_method
  type        = "AWS_PROXY"
  # API Gateway siempre invoca Lambda con POST
  integration_http_method = "POST"
  uri                     = aws_lambda_function.api.invoke_arn
}

resource "aws_lambda_permission" "apigw" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.api.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_api_gateway_rest_api.api.execution_arn}/*/*"
}

resource "aws_api_gateway_deployment" "api" {
  rest_api_id = aws_api_gateway_rest_api.api.id

  # Redespliega cuando cambian las rutas
  triggers = {
    redeploy = sha1(jsonencode([
      local.routes,
      aws_lambda_function.api.invoke_arn,
      [for m in aws_api_gateway_method.route : m.id],
      [for i in aws_api_gateway_integration.route : i.id],
    ]))
  }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_api_gateway_stage" "dev" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  deployment_id = aws_api_gateway_deployment.api.id
  stage_name    = var.stage_name
}
