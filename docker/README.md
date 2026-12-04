# Lumina-Layers Docker 部署

```sh
git clone --branch irx999/fix/docker-workshop --single-branch https://github.com/irx999/Lumina-Layers.git
cd Lumina-Layers/docker
docker compose up -d --build
docker compose ps
```

默认从本机打开 [http://127.0.0.1:8000](http://127.0.0.1:8000)。

### 局域网访问

在 `docker/.env` 中将 `LUMINA_BIND_IP` 设为宿主机的内网 IP。若 8000 端口已被占用，可用 `LUMINA_PORT` 更换宿主端口。运行 `docker compose up -d`，然后在局域网浏览器中打开该内网地址和端口。仅在可信内网使用。

配色时可在「LUT 管理」下载 LUT，再在「图像转换」选择「经典 LUT」进行预览和导出 3MF。

### 更新

拉取新提交后运行 `docker compose up -d --build`。升级已有实例时保留 `COMPOSE_PROJECT_NAME`，继续使用 `lumina-data` 和 `lumina-output` 两个卷。

## English

Clone the complete fork and run `docker compose up -d --build` from `docker/`. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) on the host.

For trusted LAN access, set `LUMINA_BIND_IP` to the host's private IP in `docker/.env` and run `docker compose up -d`. Set `LUMINA_PORT` if port 8000 is already in use. To convert an image from the LAN, download a LUT in the LUT library and use **Classic LUT** to preview and export a 3MF.

After updating the source, run `docker compose up -d --build`. Keep the existing Compose project name and volumes when upgrading.
