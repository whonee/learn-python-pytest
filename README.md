# pytest 使用手册

`pytest` 是 Python 生态中最常用的测试框架，核心能力包括：测试自动发现、普通 `assert` 断言、fixture 依赖注入、参数化、标记（marker）、插件机制，以及清晰可读的失败报告。

本文以现代 pytest（8+）的常用 API 为主。不同版本或插件的参数可能略有差异，实际使用时以 `pytest --help` 和对应插件文档为准。

## 1. 安装、约定与最小示例

### 安装

建议在项目的虚拟环境中安装：

```bash
python -m pip install -U pytest
python -m pytest --version
```

如果命令行找不到 `pytest`，使用 `python -m pytest` 可以确保调用当前 Python 解释器对应的 pytest。

### 默认测试发现规则

pytest 会自动递归查找测试文件和测试项：

| 对象 | 默认规则 |
| --- | --- |
| 测试文件 | `test_*.py` 或 `*_test.py` |
| 测试函数 | 以 `test_` 开头 |
| 测试类 | 以 `Test` 开头，且类中不能定义 `__init__` |
| 测试方法 | 测试类中以 `test_` 开头的方法 |

推荐将测试集中放在 `tests/` 目录：

```text
project/
├── pyproject.toml
├── src/
│   └── myapp/
└── tests/
    ├── conftest.py
    ├── test_calc.py
    └── integration/
        └── test_api.py
```

### 最小示例

```python
# src/myapp/calc.py
def add(a: int, b: int) -> int:
    return a + b
```

```python
# tests/test_calc.py
from myapp.calc import add


def test_add():
    assert add(2, 3) == 5


class TestNegativeNumbers:
    def test_add_negative(self):
        assert add(-1, 1) == 0
```

运行全部测试：

```bash
pytest
```

## 2. 常用运行方式

### 选择测试范围

```bash
# 运行整个目录
pytest tests/

# 运行单个文件
pytest tests/test_calc.py

# 运行单个测试函数
pytest tests/test_calc.py::test_add

# 运行测试类中的方法
pytest tests/test_calc.py::TestNegativeNumbers::test_add_negative

# 按测试名称或关键字筛选
pytest -k "login and not slow"

# 按自定义或内置标记筛选
pytest -m "api and not slow"

# 只查看收集到的测试，不执行
pytest --collect-only

# 排除指定测试
pytest --deselect tests/test_calc.py::test_add
```

### 输出与失败处理

| 命令 | 作用 |
| --- | --- |
| `pytest -q` | 简洁输出 |
| `pytest -v` 或 `pytest -vv` | 输出更详细的测试名和结果 |
| `pytest -x` | 第一个测试失败后立即停止 |
| `pytest --maxfail=3` | 累计 3 个失败或错误后停止 |
| `pytest --tb=short` | 使用简短回溯，也可选 `long`、`line`、`no` |
| `pytest --durations=10` | 显示最慢的 10 个阶段 |
| `pytest -s` | 不捕获标准输出，便于本地调试 |
| `pytest --pdb` | 测试失败时进入调试器 |
| `pytest --log-cli-level=INFO` | 实时输出日志 |
| `pytest -W error` | 将警告视为错误 |
| `pytest --strict-markers` | 未注册的 marker 直接报错 |
| `pytest --strict-config` | 配置项拼写错误直接报错 |

### 只重跑失败测试

```bash
# 只运行上一次失败的测试
pytest --lf

# 优先运行上一次失败的测试，其余测试仍会运行
pytest --ff

# 清理 pytest 缓存
pytest --cache-clear
```

`--lf` 和 `--ff` 依赖 `.pytest_cache`；如果测试目录只读，可使用 `pytest -p no:cacheprovider` 禁用缓存插件。

### 生成机器可读结果

```bash
pytest --junitxml=reports/junit.xml
```

## 3. 断言

pytest 会重写测试中的普通 `assert`，在失败时展示表达式两侧的实际值，通常不需要手写大量断言辅助函数。

```python
def test_user_name():
    user = create_user(name="alice")
    assert user.name == "alice"
```

### 浮点数比较

```python
import pytest


def test_float():
    assert 0.1 + 0.2 == pytest.approx(0.3)
    assert 1.0001 == pytest.approx(1.0, abs=1e-3)
```

### 异常断言

```python
import pytest


def test_parse_rejects_negative():
    with pytest.raises(ValueError, match=r"must be positive"):
        parse_value("-1")
```

`match` 使用正则表达式进行搜索。需要检查异常对象时：

```python
def test_get_exception_object():
    with pytest.raises(ZeroDivisionError) as exc_info:
        1 / 0

    assert "division by zero" in str(exc_info.value)
    assert exc_info.type is ZeroDivisionError
```

### 警告断言

```python
import warnings
import pytest


def test_deprecated_api():
    with pytest.warns(UserWarning, match="deprecated"):
        warnings.warn("deprecated API", UserWarning)
```

## 4. Fixture

Fixture 用于准备测试依赖和清理资源。测试函数只需要把 fixture 名称写成参数，pytest 会自动注入。

### 定义与注入

```python
import pytest


@pytest.fixture
def user():
    return {"id": 1, "name": "alice"}


def test_user_name(user):
    assert user["name"] == "alice"
```

Fixture 可以依赖其他 fixture：

```python
@pytest.fixture
def api_client(base_url):
    return HttpClient(base_url)


def test_health(api_client):
    assert api_client.get("/health").status_code == 200
```

fixture 不需要手动导入；定义在测试模块中的 fixture 仅在该模块可用，定义在 `conftest.py` 中的 fixture 可被对应目录及其子目录共享。

### 使用 `yield` 清理资源

```python
@pytest.fixture
def database_connection():
    connection = connect_database()
    try:
        yield connection
    finally:
        connection.close()
```

`yield` 之前是 setup，之后是 teardown。即使测试失败，teardown 仍会执行。

### Fixture 作用域

```python
@pytest.fixture(scope="module")
def database_schema():
    ...
```

可选作用域：

| scope | 创建和销毁频率 |
| --- | --- |
| `function` | 每个测试函数一次（默认） |
| `class` | 每个测试类一次 |
| `module` | 每个测试模块一次 |
| `package` | 每个测试包一次 |
| `session` | 整个 pytest 会话一次 |

作用域越大，重复初始化越少，但测试之间共享状态的风险也越高。另需注意：高作用域 fixture 不能依赖低作用域 fixture，例如 `session` 作用域不能直接依赖默认的 `function` 作用域 fixture，否则会出现 `ScopeMismatch`。

### 常用 Fixture 选项

```python
@pytest.fixture(
    scope="module",
    params=[1, 2],
    ids=["one", "two"],
)
def number(request):
    return request.param
```

- `scope`：指定作用域。
- `params`：让依赖该 fixture 的测试针对每个参数各运行一次。
- `ids`：为参数化结果设置可读 ID。
- `autouse=True`：在所有适用测试前自动启用，慎用，容易隐藏依赖关系。
- `name="custom_name"`：为 fixture 设置别名。
- `request`：访问 `request.param`、动态获取 fixture、注册 finalizer 等。

动态获取另一个 fixture 的示例：

```python
@pytest.fixture
def loaded_fixture(request):
    return request.getfixturevalue("target_fixture")
```

### 内置常用 Fixture

| fixture | 说明 |
| --- | --- |
| `tmp_path` | 为每个测试提供独立的 `pathlib.Path` 临时目录 |
| `tmp_path_factory` | 会话级临时目录工厂，可创建多个临时目录 |
| `monkeypatch` | 临时修改环境变量、对象属性、字典项、当前目录等，测试结束后自动恢复 |
| `capsys` | 捕获 Python 层的 `stdout` 和 `stderr` |
| `capfd` | 捕获文件描述符层的输出，适合部分 C 扩展或子进程场景 |
| `caplog` | 捕获日志记录 |
| `pytestconfig` | 读取 pytest 配置和命令行选项 |
| `request` | 获取当前测试上下文、fixture 参数和 finalizer |

`monkeypatch` 与 `tmp_path` 示例：

```python
import myapp.settings as settings


def test_config(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setattr(settings, "TIMEOUT", 3)

    config_file = tmp_path / "config.json"
    config_file.write_text('{"debug": true}', encoding="utf-8")

    assert config_file.exists()
```

捕获标准输出：

```python
def test_cli_output(capsys):
    print("done")
    captured = capsys.readouterr()

    assert captured.out.strip() == "done"
    assert captured.err == ""
```

捕获日志：

```python
import logging


def test_log_output(caplog):
    logger = logging.getLogger("myapp")

    with caplog.at_level(logging.INFO, logger="myapp"):
        logger.info("created")

    assert "created" in caplog.text
```

### `conftest.py`

`conftest.py` 用于集中放置共享 fixture 和 pytest hook，pytest 会自动加载，不需要、也不应该通过 `import conftest` 使用其中的 fixture。

```text
project/
├── conftest.py              # 全项目共享
├── src/
│   └── myapp/
└── tests/
    ├── conftest.py          # tests 目录共享
    ├── unit/
    │   └── test_calc.py
    └── integration/
        ├── conftest.py      # integration 目录共享
        └── test_api.py
```

子目录中的同名 fixture 会覆盖上层 fixture。普通的业务辅助函数建议放在独立的工具模块中，通过正常 import 使用。

## 5. 参数化

### 参数化测试函数

```python
import pytest


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (1, 1, 2),
        (2, 3, 5),
        (-1, 1, 0),
    ],
    ids=["one_plus_one", "two_plus_three", "negative"],
)
def test_add(a, b, expected):
    assert add(a, b) == expected
```

### 多组参数组合

叠加多个 `parametrize` 会产生笛卡尔积：

```python
@pytest.mark.parametrize("x", [1, 2])
@pytest.mark.parametrize("y", [10, 20])
def test_multiply(x, y):
    assert x * y == y * x
```

上例会生成 4 个测试。

### 使用 `pytest.param`

`pytest.param` 可以为某一组参数单独设置 ID 或 marker：

```python
@pytest.mark.parametrize(
    "value",
    [
        pytest.param(2, id="valid"),
        pytest.param(0, marks=pytest.mark.xfail(reason="not supported yet")),
    ],
)
def test_parser(value):
    assert parse_value(value) > 0
```

### 间接参数化 Fixture

`indirect=True` 表示参数值先传给 fixture，而不是直接传给测试函数：

```python
@pytest.fixture
def client(request):
    return {"backend": request.param}


@pytest.mark.parametrize("client", ["sqlite", "memory"], indirect=True)
def test_client(client):
    assert client["backend"] in {"sqlite", "memory"}
```

## 6. Marker 与跳过、预期失败

### 内置 marker

```python
import sys
import pytest


@pytest.mark.skip(reason="功能尚未启用")
def test_feature():
    ...


@pytest.mark.skipif(
    sys.version_info < (3, 10),
    reason="需要 Python 3.10+",
)
def test_new_syntax():
    ...


@pytest.mark.xfail(reason="已知缺陷", strict=True)
def test_known_bug():
    assert parse_value("bad") == 0
```

- `skip`：直接跳过测试。
- `skipif`：条件满足时跳过。
- `xfail`：预期失败，默认不算测试失败；`strict=True` 时，如果测试意外通过，会按失败处理。
- 测试内部也可以调用 `pytest.skip("原因")`、`pytest.xfail("原因")`。
- 缺少可选依赖时，可在调用处使用 `pytest.importorskip("some_package")`。

### 自定义 marker

```python
@pytest.mark.slow
def test_full_export():
    ...


@pytest.mark.integration
def test_payment_gateway():
    ...
```

自定义 marker 应在配置中注册，避免出现 `PytestUnknownMarkWarning`：

```toml
[tool.pytest.ini_options]
markers = [
    "slow: 运行时间较长的测试",
    "integration: 依赖外部服务的集成测试",
]
```

注册后即可使用：

```bash
pytest -m slow
pytest -m "integration and not slow"
pytest -m "not slow"
```

## 7. 配置文件

pytest 常用配置文件包括 `pytest.ini`、`pyproject.toml`，较新版本也支持 `pytest.toml`。同一个项目建议只保留一个主要配置入口，减少优先级和理解成本。

### `pyproject.toml` 示例

```toml
[tool.pytest.ini_options]
minversion = "8.0"
testpaths = ["tests"]
pythonpath = ["src"]
addopts = ["-ra", "--strict-markers", "--strict-config"]
markers = [
    "slow: 运行时间较长的测试",
    "integration: 依赖外部服务的集成测试",
]
```

### `pytest.ini` 示例

```ini
[pytest]
testpaths = tests
pythonpath = src
addopts = -ra --strict-markers --strict-config
markers =
    slow: 运行时间较长的测试
    integration: 依赖外部服务的集成测试
```

常用配置项：

| 配置项 | 说明 |
| --- | --- |
| `testpaths` | 未显式指定路径时，pytest 搜索哪些目录 |
| `pythonpath` | 将指定目录加入导入路径，例如 `src` |
| `addopts` | 默认追加的命令行参数 |
| `markers` | 注册自定义 marker |
| `python_files` | 自定义测试文件名规则 |
| `python_functions` | 自定义测试函数名规则 |
| `python_classes` | 自定义测试类名规则 |
| `norecursedirs` | 递归收集时排除的目录 |
| `filterwarnings` | 控制哪些警告被忽略或提升为错误 |

命令行参数可以覆盖配置文件中的行为。临时清空 `addopts`：

```bash
pytest -o addopts=""
```

也可以通过环境变量附加参数：

```bash
PYTEST_ADDOPTS="-q" pytest
```

## 8. 自定义命令行选项与 Hook

简单扩展可以直接写在 `conftest.py` 中。例如添加 `--base-url` 参数：

```python
# conftest.py
import pytest


def pytest_addoption(parser):
    parser.addoption(
        "--base-url",
        action="store",
        default="http://localhost:8000",
    )


@pytest.fixture(scope="session")
def base_url(pytestconfig):
    return pytestconfig.getoption("base_url")
```

```python
def test_health(base_url):
    assert base_url.startswith("http")
```

```bash
pytest --base-url=http://127.0.0.1:9000
```

常见 hook：

| hook | 常见用途 |
| --- | --- |
| `pytest_addoption` | 添加命令行或 ini 选项 |
| `pytest_configure` | 会话级初始化 |
| `pytest_collection_modifyitems` | 修改收集到的测试列表、顺序或 marker |
| `pytest_sessionfinish` | 会话结束时汇总结果或清理资源 |

独立插件通常通过包元数据中的 `pytest11` entry point 注册 hook；局部扩展放在 `conftest.py` 即可。

## 9. 常用 pytest 插件

插件安装后通常会自动启用。查看配置与插件加载情况：

```bash
pytest --trace-config
```

临时禁用某个插件：

```bash
pytest -p no:randomly
```

### 插件速查

| 插件 | 简要说明 | 常规用法 |
| --- | --- | --- |
| [`pytest-cov`](https://pytest-cov.readthedocs.io/) | 统计代码覆盖率 | `pytest --cov=myapp --cov-report=term-missing` |
| [`pytest-xdist`](https://pytest-xdist.readthedocs.io/) | 多进程并行执行测试 | `pytest -n auto` |
| [`pytest-mock`](https://pytest-mock.readthedocs.io/) | 提供自动清理的 `mocker` fixture | 测试参数中使用 `mocker.patch(...)` |
| [`pytest-asyncio`](https://pytest-asyncio.readthedocs.io/) | 运行 `async def` 测试和异步 fixture | 配置 `asyncio_mode = "auto"`，或使用 `@pytest.mark.asyncio` |
| [`pytest-timeout`](https://github.com/pytest-dev/pytest-timeout) | 为测试设置超时，防止卡死 | `pytest --timeout=10` |
| [`pytest-rerunfailures`](https://pytest-rerunfailures.readthedocs.io/) | 自动重跑失败测试 | `pytest --reruns 2 --reruns-delay 1` |
| [`pytest-randomly`](https://github.com/pytest-dev/pytest-randomly) | 随机化测试顺序和随机种子 | `pytest --randomly-seed=123456` |
| [`pytest-html`](https://pytest-html.readthedocs.io/) | 生成 HTML 测试报告 | `pytest --html=report.html --self-contained-html` |
| [`pytest-django`](https://pytest-django.readthedocs.io/) | Django 测试集成 | `@pytest.mark.django_db`，使用 `client`、`settings` 等 fixture |
| [`pytest-benchmark`](https://pytest-benchmark.readthedocs.io/) | 函数性能基准测试 | 测试参数中使用 `benchmark`，或运行 `pytest --benchmark-only` |
| [`pytest-env`](https://pypi.org/project/pytest-env/) | 从配置中设置测试环境变量 | 配置 `[tool.pytest_env]` 或 `[pytest] env` |
| [`pytest-sugar`](https://pypi.org/project/pytest-sugar/) | 改进终端进度和结果展示 | 安装后自动生效；`pytest -p no:sugar` 可关闭 |

### 覆盖率与并行执行

```bash
python -m pip install pytest-cov pytest-xdist

pytest \
  --cov=myapp \
  --cov-branch \
  --cov-report=term-missing \
  --cov-report=html:htmlcov \
  --cov-fail-under=90

pytest -n auto
pytest -n 4 --dist loadfile
```

- `pytest-cov` 的 HTML 报告默认生成在 `htmlcov/index.html`。
- `pytest-xdist` 每个 worker 都是独立进程，`session` fixture、全局变量和内存缓存通常不会在 worker 间共享。
- 使用 xdist 前，应确保测试之间相互独立，且不争用同一文件、端口、数据记录等共享资源。
- `--dist loadfile` 尽量将同一文件的测试分给同一个 worker；`--dist loadscope` 按模块或类分组。

### Mock：`pytest-mock`

```bash
python -m pip install pytest-mock
```

```python
def test_fetch(mocker):
    send = mocker.patch(
        "myapp.client.send",
        return_value={"ok": True},
    )

    assert fetch() == {"ok": True}
    send.assert_called_once()
```

`mocker` 提供 `patch`、`patch.object`、`spy`、`stub` 等能力，并在每个测试结束后自动撤销修改。应修补“被查找的位置”，例如测试 `myapp.service` 中的 `client.send` 调用时，需要根据实际导入方式确定 patch 目标。

### 异步测试：`pytest-asyncio`

```bash
python -m pip install pytest-asyncio
```

如果项目只使用 asyncio，推荐启用 auto 模式：

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
```

若使用 `pytest.ini`，则写 `asyncio_mode = auto`。

```python
async def test_fetch_value():
    assert await fetch_value() == 42
```

默认是 strict 模式，此时需要显式标记测试：

```python
import pytest


@pytest.mark.asyncio
async def test_fetch_value():
    assert await fetch_value() == 42
```

strict 模式下，异步 fixture 还需要使用 `@pytest_asyncio.fixture`。如果项目同时支持 asyncio、Trio 或其他异步后端，应优先明确选择对应的异步测试插件，避免多个插件争夺同一批测试。

### 超时、重试与随机顺序

```bash
python -m pip install pytest-timeout pytest-rerunfailures pytest-randomly

pytest --timeout=10
pytest --reruns 2 --reruns-delay 1
pytest --randomly-seed=123456
```

单个测试设置超时：

```python
@pytest.mark.timeout(5)
def test_slow_operation():
    ...
```

- 超时用于防止测试卡死，不等同于性能测试。
- `pytest-rerunfailures` 只适合已知的偶发外部问题；重试成功并不代表根因已解决。
- `pytest-randomly` 会在运行开始时打印随机种子。测试失败时用相同 `--randomly-seed` 可复现顺序依赖问题。

### 报告：`pytest-html`

```bash
python -m pip install pytest-html
pytest --html=reports/test-report.html --self-contained-html
```

`--self-contained-html` 会尽量把样式和资源内嵌到单个 HTML 文件中，便于分享和归档。

### Django：`pytest-django`

```bash
python -m pip install pytest-django
```

```ini
[pytest]
DJANGO_SETTINGS_MODULE = myproject.settings
```

```python
import pytest


@pytest.mark.django_db
def test_create_user(django_user_model):
    user = django_user_model.objects.create_user(
        username="alice",
        password="secret",
    )
    assert user.pk is not None


def test_health(client):
    response = client.get("/health/")
    assert response.status_code == 200
```

`pytest-django` 会提供 `client`、`settings`、`django_user_model`、`admin_client` 等 fixture。需要访问数据库的测试通常要加 `@pytest.mark.django_db`；常用 `--reuse-db` 复用测试数据库，使用 `--create-db` 强制重建。

### 性能基准：`pytest-benchmark`

```bash
python -m pip install pytest-benchmark
```

```python
def test_sort_benchmark(benchmark):
    result = benchmark(sorted, [3, 1, 2])
    assert result == [1, 2, 3]
```

```bash
pytest --benchmark-only
pytest --benchmark-json=benchmark.json
```

benchmark 测试依赖机器负载和环境，结果应放在稳定环境中对比，不建议在共享 CI 环境中用绝对耗时作为严格断言。

### 环境变量：`pytest-env`

```bash
python -m pip install pytest-env
```

```toml
[tool.pytest_env]
APP_ENV = "test"
DEBUG = "0"
```

```python
import os


def test_environment():
    assert os.environ["APP_ENV"] == "test"
    assert os.environ["DEBUG"] == "0"
```

`pytest-env` 适合固定测试环境变量；仅需在单个测试中临时修改环境时，优先使用内置的 `monkeypatch.setenv()`。

旧版本 `pytest-env` 若不支持 `[tool.pytest_env]`，可以在 `pytest.ini` 中使用：

```ini
[pytest]
env =
    APP_ENV=test
    DEBUG=0
```

## 10. 实践建议

- 每个测试聚焦一个行为，名称直接表达预期，例如 `test_rejects_empty_password`。
- 测试应相互独立、可重复，不依赖执行顺序；建议定期用 `pytest-randomly` 检查顺序依赖。
- 使用 fixture 管理外部依赖和资源，setup/teardown 成对出现；需要清理时使用 `yield` 或 `addfinalizer`。
- 文件输出优先使用 `tmp_path`，避免固定文件名造成并发和残留数据问题。
- Mock 应放在网络、时钟、文件系统、第三方服务等边界，不要 mock 正在验证的核心逻辑。
- 临时状态优先使用 `monkeypatch`、`tmp_path`、`caplog` 等内置 fixture，减少手工清理。
- 将慢测试和集成测试标记为 `slow`、`integration`，本地默认运行快速测试，CI 再运行完整套件。
- 覆盖率是发现盲区的工具，不是唯一质量指标；关键边界和失败路径通常比单纯堆高百分比更重要。
- 只在确认是偶发外部故障时使用重试，并保留失败日志，避免长期掩盖不稳定测试。

## 11. 常见问题

| 现象 | 常见原因与处理 |
| --- | --- |
| 找不到 fixture | 拼写错误、fixture 未定义在可访问的测试模块或上层 `conftest.py` 中；不要通过 `from conftest import ...` 使用 fixture |
| `ScopeMismatch` | 高作用域 fixture 依赖了低作用域 fixture；调整依赖或作用域 |
| async 测试被跳过 | pytest-asyncio 默认 strict 模式未添加 `@pytest.mark.asyncio`；添加 marker 或启用 `asyncio_mode = "auto"` |
| 配置没有生效 | pytest 根目录或配置文件选择不符合预期；在项目根目录运行，或用 `pytest -c <config>`、`pytest --trace-config` 检查 |
| 出现未知 marker 警告 | 自定义 marker 未在 `markers` 中注册；可使用 `--strict-markers` 尽早暴露拼写错误 |
| xdist 下测试互相影响 | 使用了共享文件、端口、数据库记录或进程内全局状态；为每个 worker 隔离资源 |
| teardown 没有执行 | 未使用 `yield` 风格 fixture，或 setup 中提前 `return`；在使用资源后通过 `yield` 交出控制权 |

## 12. 官方文档

- [pytest 官方文档](https://docs.pytest.org/en/stable/)
- [How to use fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- [How to parametrize fixtures and test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [How to mark test functions with attributes](https://docs.pytest.org/en/stable/how-to/mark.html)
- [Configuration reference](https://docs.pytest.org/en/stable/reference/customize.html)
- [pytest 插件列表](https://docs.pytest.org/en/stable/reference/plugin_list.html)
