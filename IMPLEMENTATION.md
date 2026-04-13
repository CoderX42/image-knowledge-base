# 图片知识库系统 - 实现文档

## 概述

本次实现了一个完整的图片知识库系统，支持 AI 自动分类、语义搜索、多数据源导入（本地文件夹、用户上传、Web 爬虫）。

## 实现日期

2026-04-13

## 项目结构

```
image-knowledge-base/
├── backend/
│   ├── app/
│   │   ├── api/              # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── images.py      # 图片上传/管理 API
│   │   │   ├── search.py      # 搜索 API
│   │   │   ├── crawler.py     # 爬虫 API
│   │   │   └── folders.py     # 文件夹同步 API
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py      # 环境配置 (Pydantic Settings)
│   │   │   ├── database.py    # PostgreSQL 异步连接
│   │   │   └── vector_db.py   # Qdrant 向量数据库
│   │   ├── models/            # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── image.py       # Image 表结构
│   │   │   └── folder.py      # Folder 表结构
│   │   ├── services/          # 业务逻辑服务
│   │   │   ├── __init__.py
│   │   │   ├── clip_service.py    # CLIP 模型编码
│   │   │   ├── classifier.py     # ViT 图像分类
│   │   │   ├── ocr_service.py     # PaddleOCR 文字识别
│   │   │   ├── image_processor.py # 图片处理管道
│   │   │   ├── crawler.py         # 网页爬虫
│   │   │   └── folder_sync.py     # 文件夹监控
│   │   ├── tasks/              # Celery 任务 (预留)
│   │   └── main.py             # FastAPI 应用入口
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── index.js        # API 客户端
│   │   ├── pages/
│   │   │   ├── UploadPage.jsx  # 上传页面
│   │   │   ├── SearchPage.jsx  # 搜索页面
│   │   │   ├── GalleryPage.jsx # 图库页面
│   │   │   └── FolderPage.jsx  # 文件夹管理页面
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docker/
│   ├── docker-compose.yml      # PostgreSQL, Redis, Qdrant, MinIO
└── README.md
```

## 核心模块实现

### 1. AI 服务层

#### CLIP 图像编码 (`clip_service.py`)
- 使用 `openai/clip-vit-base-patch32` 模型
- 支持图像向量化 (512 维) 和文本向量化
- 提供相似度计算和语义搜索能力

#### 图像分类 (`classifier.py`)
- 使用 `google/vit-base-patch16-224` 模型
- 返回 ImageNet top-5 分类结果
- 提取 AI 标签

#### OCR 文字识别 (`ocr_service.py`)
- 使用 PaddleOCR
- 支持多语言识别
- 返回文本内容和位置信息

#### 图片处理管道 (`image_processor.py`)
- 缩略图生成 (256x256)
- 元数据提取 (尺寸、格式、大小)
- 调用 CLIP、OCR、分类器
- 存储向量到 Qdrant

### 2. API 层

#### 图片 API (`images.py`)
```
POST /api/images/upload          # 单图上传
POST /api/images/upload/batch    # 批量上传
GET  /api/images/                # 列表查询
GET  /api/images/{id}            # 详情
GET  /api/images/by-tag/{tag}     # 按标签查询
DELETE /api/images/{id}          # 删除
```

#### 搜索 API (`search.py`)
```
GET /api/search/semantic?q=关键词    # 语义搜索 (向量相似度)
GET /api/search/keyword?q=关键词      # 关键词搜索 (PostgreSQL FTS)
GET /api/search/hybrid?q=关键词       # 混合搜索
GET /api/search/by-tag/{tag}          # 按标签搜索
```

#### 文件夹 API (`folders.py`)
```
POST /api/folder/                  # 添加文件夹
GET  /api/folder/                  # 列表
POST /api/folder/sync              # 立即同步
POST /api/folder/watch            # 开始监控
POST /api/folder/unwatch          # 停止监控
DELETE /api/folder/{id}           # 删除
```

#### 爬虫 API (`crawler.py`)
```
POST /api/crawler/start           # 启动爬虫
POST /api/crawler/crawl-sync      # 同步爬取
GET  /api/crawler/status          # 状态
```

### 3. 数据模型

#### Image 表
- id, filename, original_filename, file_path, thumbnail_path
- file_size, mime_type, width, height
- clip_vector_id, ocr_text, ai_tags, ai_description
- source_type, source_path, folder_id
- created_at, updated_at, indexed_at

#### Folder 表
- id, name, path, is_active, scan_interval
- last_scanned_at, created_at

### 4. 前端页面

- **UploadPage**: 拖拽上传组件，显示已上传图片预览
- **SearchPage**: 支持语义/关键词/混合搜索，显示结果卡片
- **GalleryPage**: 图片网格展示，支持来源筛选
- **FolderPage**: 文件夹管理表格，支持同步/监控/删除

## 技术栈

| 组件 | 技术选型 |
|------|----------|
| 后端框架 | FastAPI + Pydantic |
| 数据库 | PostgreSQL (异步 asyncpg) |
| 向量数据库 | Qdrant |
| 任务队列 | Celery + Redis |
| CLIP 模型 | openai/clip-vit-base-patch32 |
| 分类模型 | google/vit-base-patch16-224 |
| OCR | PaddleOCR |
| 前端 | React 18 + Ant Design 5 + Vite |
| 文件监控 | watchdog |

## 启动方式

### 1. 启动基础设施
```bash
docker-compose up -d
```

### 2. 安装后端依赖
```bash
cd backend
pip install -r requirements.txt
```

### 3. 启动后端
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 4. 启动前端
```bash
cd frontend
npm install
npm run dev
```

## 代码统计

- 总计: 2137 行新增代码，4 行删除

## 下一步优化建议

1. 添加 Celery 异步任务处理图片上传
2. 实现增量同步和断点续传
3. 添加用户认证和权限管理
4. 实现更复杂的爬虫策略
5. 添加图片编辑和标注功能
