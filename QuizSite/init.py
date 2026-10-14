from flask import * # type: ignore
import json
VERSION = "0.0.0"

app : Flask = Flask(__name__)
config : dict = app.config
# load config
config.from_file("config.json", load = json.load)
app.logger.debug("Flask app initialized. [%s]", VERSION)
# init jinja
app.jinja_env.trim_blocks = True
app.jinja_env.lstrip_blocks = True
app.jinja_env.keep_trailing_newline = False
