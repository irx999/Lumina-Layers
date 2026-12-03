# Lumina-Layers Docker 部署

这是个人 fork 的部署方式。需要完整源码和 Docker Compose v2，当前镜像目标是 Linux amd64。不要只复制 YAML：构建上下文是仓库根目录。

```sh
git clone --branch irx999/fix/docker-workshop --single-branch https://github.com/irx999/Lumina-Layers.git
cd Lumina-Layers/docker
docker compose up -d --build
docker compose ps
```

只有一个配置文件 [`docker-compose.yml`](docker-compose.yml)。打开
[http://127.0.0.1:8000](http://127.0.0.1:8000)，用户名 `lumina`，用下面的命令在自己的终端查看首次启动生成的密码：

```sh
docker compose exec -T lumina cat /data/workshop-access/password
```

密码保存在数据卷里，重启或重新构建不会改变。不要把命令输出贴到公开位置。

## 环境变量

在 `docker/.env` 设置，改完运行 `docker compose up -d`：

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `LUMINA_WORKSHOP_MODE` | `private` | 默认支持社区插件；改为 `restricted` 恢复上游的浏览器工坊限制。两种模式都保留登录。 |
| `LUMINA_PORT` | `8000` | 宿主机端口，容器内固定为 `8000`。 |
| `LUMINA_PRIVATE_WORKSHOP_ORIGIN` | 本机回环地址与宿主机端口 | 用内网 HTTPS 反代时，设为浏览器实际访问的地址，如 `https://studio.example.com`，不要带路径或末尾斜杠。 |

默认只发布到宿主机回环地址。远程使用时走 SSH 端口转发，或走可信内网 HTTPS 反代，
保留外部 `Host` 和 `Authorization`；不要直接把容器端口暴露到公网。
[工坊权限与兼容性](workshop.md)有详细说明。

## 更新和旧项目迁移

- 更新分支后，在 `docker/` 运行 `docker compose up -d --build`。如果之前启动时用了两份 Compose 文件，更新后不再传 `-f`。
- 默认 Compose 项目名是 `lumina-layers`。已部署过的话，先用 `docker compose ls` 核对旧项目名；如果不同，在 `docker/.env` 保留旧的 `COMPOSE_PROJECT_NAME`。带上原端口等配置，再重建同一项目，继续使用原来的 `lumina-data` 和 `lumina-output` 卷。
- 从旧的两文件部署切过来，会首次生成新密码，工坊模块和项目数据不随密码变化。不要执行 `docker compose down -v`。
- 群晖同样需要完整仓库目录。两卷若改成 NAS 绑定目录，确保容器 UID/GID 10001 可写。
- 启动问题看 `docker compose logs --tail=100 lumina`；镜像大小看 `docker compose images`。
  后端使用 Python 3.14 + uv，前端使用 Node 22 + pnpm，未提交 `uv.lock`。

## English

Clone the complete fork and run `docker compose up -d --build` from `docker/`.
Use the generated password and username `lumina`. The default `private` mode supports community Workshop modules;
set `LUMINA_WORKSHOP_MODE=restricted` to restore upstream Workshop restrictions.
Both modes require authentication. The service binds to loopback by default.
Keep your existing Compose project name and volumes when upgrading.
