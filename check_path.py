import os
print("当前工作目录:", os.getcwd())
print("styles文件夹是否存在:", os.path.exists('styles'))
if os.path.exists('styles'):
    print("styles文件夹内容:", os.listdir('styles'))
