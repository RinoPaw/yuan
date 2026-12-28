from serve import app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.wrappers import Response
from werkzeug.serving import run_simple
run_simple('127.0.0.1',5076,DispatcherMiddleware(Response('404',status=404),{'/before':app}))
