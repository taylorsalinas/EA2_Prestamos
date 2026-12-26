output "table_name" {
  value = aws_dynamodb_table.prestamos.name
}

output "lambda_name" {
  value = aws_lambda_function.api.function_name
}

output "role_arn" {
  value = aws_iam_role.lambda.arn
}

output "api_id" {
  value = aws_api_gateway_rest_api.api.id
}

output "stage_name" {
  value = aws_api_gateway_stage.dev.stage_name
}

output "api_url" {
  description = "URL del stage desde tu PC"
  value       = "${var.aws_endpoint}/restapis/${aws_api_gateway_rest_api.api.id}/${aws_api_gateway_stage.dev.stage_name}/_user_request_"
}

output "api_url_interna" {
  description = "URL del stage desde el contenedor frontend"
  value       = "${var.internal_endpoint}/restapis/${aws_api_gateway_rest_api.api.id}/${aws_api_gateway_stage.dev.stage_name}/_user_request_"
}
