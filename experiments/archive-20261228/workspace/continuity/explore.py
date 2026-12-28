import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 exec(open('path.py').read().replace('for L in [32,64]:','for L in [32,64]:').replace(' assert not file.read(1)',"""    exec(open('checkpos.py').read())
 assert not file.read(1)"""))
