# Docker 创意工坊

同一份 [`docker-compose.yml`](docker-compose.yml) 用 `LUMINA_WORKSHOP_MODE` 控制行为：

- `private`（默认）：登录后可在浏览器中安装、打开社区和本地模块，无需 Electron。支持的模块后端在容器里运行。
- `restricted`：恢复上游的浏览器工坊限制。不删除已安装模块、工程或缓存，也不关闭实例登录。

例如在 `docker/.env` 添加 `LUMINA_WORKSHOP_MODE=restricted`，再执行 `docker compose up -d`。
删除该行可恢复默认模式。启动、登录和旧数据卷迁移见 [Docker 部署说明](README.md)。

模块审核、撤销、权限和未审核后端的首次确认都保留。Studio 后端使用 Python 3.14；
工坊后端按模块清单使用独立的 Python 3.12，由 uv 准备后放在 `/data/workshop` 复用。

这是单操作者实例，不是多人隔离沙箱。普通浏览器不具备 Electron 的网络拦截能力；
模块后端以容器用户身份运行，可以访问该用户可读写的数据。只安装信任的模块，不挂载
Docker socket 或无关目录。Windows/macOS 专属集成、直接读取客户端本地路径、
启动客户端切片器等桌面能力不由容器提供。
