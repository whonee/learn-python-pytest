

## 命令行
- 指定测试节点: tests/test_sample1.py::TestSample1::test_in_TestSample_1
- -q: 安静模式，减少输出
- -v: 详细模式, v越多越详细
- -k: 按名称筛选，字串匹配所有测试节点，支持逻辑表达式 -k "ans or raise"
- -x: 首次失败时停止
- --maxfail: 指定几次错误后停止
- -rs: 显示skip原因，命令参数单独写出来
- -rx: 显示xfail原因


## pytest-cov
pytest --cov
- --cov=python_pytest.stats :指定只统计stats模块
- --cov-report=term-missing : 列出missing的代码行
- --cov-report=html : 生成html报告
- --cov-fail-under=80 :在覆盖率低于阈值时，整个测试套件标记失败

## pytest-xdist
- -n auto : 根据cpu核心数决定启动几个worker， 也可以指定具体数量
- --dist : 分配策略
    - loadfile : 同一个文件分配给同一个worker, 文件级别fixture不会在多进程里重复初始化
    - loadscope : 按模块或类分组，类内顺序执行，类之间并行

- workerinput属性 ： 判断当前进程是不是worker，可以用来防止session级别fixture在worker进程执行某些操作
    用法: hasattr(request.config, "workerinput") # worker进程返回True, 主进程返回False


## pytest-html

pytest --html=report.html : 生成html报告

- --self-contained-html: 单html文件，内联css js

## unittest.mock vs pytest-mock
unittest.mock.patch 噪声大
pytest-mock 提供mocker fixture，方便简洁