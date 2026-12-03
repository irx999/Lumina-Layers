# Docker 创意工坊（fork 专用）

默认的 `docker compose up` 仍保留上游的浏览器限制。自己的私有实例可以加
`compose.workshop.yaml`，让浏览器安装并运行社区和本地模块，包括支持 Linux x86_64
且依赖可获取的 Python 后端。不需要 Electron。模块的审核状态、撤销、权限和首次执行
确认不变，未审核后端不会自动授权。

在本仓库的 `docker/` 目录执行一次（密码已创建时不要重跑）：

```sh
mkdir -p -m 700 .compose-secrets
(umask 077; set -C; openssl rand -hex 24 > .compose-secrets/workshop-password)
chmod 0444 .compose-secrets/workshop-password
docker compose -f compose.yaml -f compose.workshop.yaml up -d --build
```

用 `http://127.0.0.1:8000` 打开，用户名 `lumina`，密码是文件中的一行。
密码目录保持 0700；单个密码文件需要让容器内非 root 用户可读。不放进 Git，也不要把密码加到
URL。用原 Compose 项目名启动，保留之前的 `lumina-data`、`lumina-output` 卷。
工坊模块、运行环境与缓存使用 `/data/workshop`。Studio 服务仍用 Python 3.14；
工坊后端按模块清单使用独立的 Python 3.12，首次准备时由 uv 下载，随后复用。

- **从另一台电脑访问：**可以用 SSH 端口转发访问本机的 `127.0.0.1`。也可通过可信内网
  的 HTTPS 反代访问：例如在 `docker/.env` 写入
  `LUMINA_PRIVATE_WORKSHOP_ORIGIN=https://studio.example.com`。反代应保留外部
  `Host`（包括非默认端口）与 `Authorization`，应用端口仍只绑定回环。不要在外部用 HTTP
  或直接暴露后端。切换端口时 URL 和 `LUMINA_PORT` 要一致。
- **信任边界：**这是单操作者实例，不是多租户沙箱。前端模块仍在不允许同源访问的 iframe
  中运行，但普通浏览器不具备 Electron 的网络拦截能力。后端模块则以容器用户身份执行，
  可以访问该用户可读写的数据。只安装你信任的模块，不挂载 Docker socket 或无关目录。
- **仍然依赖桌面的功能：**浏览器不会操控客户端的本地文件路径、Windows/macOS
  专属模块或启动本机切片器。使用模块提供的浏览器选文件、上传和下载入口。
- **回退：**同目录执行 `docker compose up -d`（不带覆盖文件）即可回到原来的模式，
  无需删除数据卷。

## English

The optional Compose override enables trusted community and local Workshop modules
in a private, single-operator browser deployment. Review, explicit backend consent,
and revocation checks remain in force. Use the commands above and sign in as
`lumina` with the generated password. Remote access requires a private SSH tunnel
or an HTTPS reverse proxy that preserves Host and Authorization; keep the backend on
loopback and off the public internet. Only install trusted modules. A browser is not
the Electron network sandbox, and native module backends share the container user's
permissions. Desktop-only OS integrations are unchanged.
