# Runs the service for debugging
param(
	$port = 5432
)
Push-Location QuizSite
try
{
	python -m flask --app "main.py" run --port $port --debug
}
finally
{
	Pop-Location
}
