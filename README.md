# Video Retrieval System for AIC 2025

**An Optimization-Driven Fusion Framework of Vision-Language Foundation Models for Large-Scale Video Retrieval**

[![Paper](https://img.shields.io/badge/Paper-SOICT%202025-blue)](SOICT_2025__springer_W1_NaiveNotNice__Team.pdf)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📝 Overview

This repository contains the implementation of **Team W1-NaiveNotNice**'s solution for the **2025 Ho Chi Minh City AI Challenge**. Our system addresses the challenge of retrieving specific moments, objects, or complex multi-event sequences from large-scale video repositories through an optimization-driven multimodal fusion framework.

### Key Features

- **🔍 Multi-Modal Search**: Unified framework integrating text, image, OCR, ASR, and web-driven query expansion
- **🎯 Temporal Event Retrieval**: Specialized mode for complex sequential queries with temporal constraints
- **🧠 Multiple Vision-Language Models**: 
  - CLIP ViT-H/14 QuickGELU
  - CLIP ViT-bigG/14 (CLIPA)
  - BEiT-3
  - SigLIP2
- **⚡ Hybrid Backend**: Milvus (vector DB) + Elasticsearch (sparse retrieval) for efficient search
- **🎨 Interactive Web UI**: Real-time search interface with chat-based query refinement
- **🔄 Adaptive Fusion**: Bandit-style optimization that balances ranking quality and latency

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Web UI (FastAPI)                        │
│                   Template + CSS + JavaScript                   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────────┐
│                     Search Manager                              │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │  General Search  │  │ Temporal Search  │                    │
│  │   (Single Frame) │  │ (Multi-Event)    │                    │
│  └──────────────────┘  └──────────────────┘                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼──────┐  ┌────────▼────────┐
│ Vision-Language│  │   Sparse    │  │  Query Expansion│
│     Models     │  │  Retrieval  │  │   (LLM + Web)   │
│                │  │             │  │                 │
│ • CLIP H/14    │  │ • OCR       │  │ • Gemini 2.5    │
│ • CLIP bigG/14 │  │ • ASR       │  │ • Google Search │
│ • BEiT-3       │  │ • Captions  │  │                 │
│ • SigLIP2      │  │             │  │                 │
└────────┬───────┘  └──────┬──────┘  └────────┬────────┘
         │                 │                   │
    ┌────▼────┐       ┌────▼────┐        ┌────▼────┐
    │ Milvus  │       │ElasticSe│        │ Image   │
    │ Vector  │       │  arch   │        │ Crawler │
    │   DB    │       │  (BM25) │        │         │
    └─────────┘       └─────────┘        └─────────┘
```

### Search Modes

1. **General Search**: Single-frame retrieval using weighted fusion of multiple retrieval methods
2. **Temporal Search**: Multi-event sequence retrieval with:
   - Same-video consistency constraints
   - Temporal ordering enforcement
   - Event-level scoring

## User Interface

The system provides an intuitive web-based interface for video retrieval with the following features:

![System Interface](images/general-search.png)

**Key UI Components:**
- **Search Input**: Text-based query interface with support for natural language queries
- **Model Selection**: Toggle individual retrieval methods (CLIP variants, BEiT-3, SigLIP2, OCR, ASR, Image Caption, Google Search)
- **Search Modes**: Switch between General Search and Temporal Search modes
- **Query Management**: Support for multiple sequential queries in temporal mode
- **Results Grid**: Visual display of retrieved keyframes with video information
- **Video Browser**: Click on video names to explore all frames from that video
- **Image Upload**: Drag-and-drop or upload images for similarity search
- **Chat Interface**: Real-time query refinement and assistance through integrated chat

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- NVIDIA GPU (recommended for optimal performance)
- At least 16GB RAM
- 100GB+ free disk space for data

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/NgDinhKhoi0709/Video-Retrieval-System.git
cd Video-Retrieval-System
```

2. **Set up environment variables**
```bash
# Create .env file
cat > .env << EOF
GEMINI_KEYS=your_gemini_api_key_1,your_gemini_api_key_2
GEMINI_MODEL_NAME=gemini-2.5-flash
COHERE_API_KEY=your_cohere_api_key

# Optional: Override TopK configurations
TOPK_NORMAL=200
TOPK_TEMPORAL=200
TOPK_PREV=250
TOPK_IS=200
EOF
```

3. **Prepare data structure**
```bash
# Ensure your data directory follows this structure:
data/
├── keyframe/          # Video keyframes (extracted frames)
├── video/             # Original video files
├── index/             # Pre-computed embeddings
│   ├── beit3.bin
│   ├── dense/         # Dense embeddings from VLMs
│   └── sparse/        # Sparse data (OCR, ASR, captions)
├── metadata/
│   ├── fps_mapping.json
│   ├── metadata.json
│   └── path_keyframe.json
└── URL/               # Video metadata and URLs
```

4. **Start the services**
```bash
# Start all services (Elasticsearch, Milvus, Web, Chat, Nginx)
docker-compose up -d

# Check service health
docker-compose ps
```

5. **Index your data** (first time only)

```bash
# Enter the web container
docker exec -it web bash

# Index vector embeddings to Milvus
python app/vector_database/index.py

# Index sparse data (OCR, ASR, captions) to Elasticsearch
python app/elastic_search/index.py

# Exit container
exit
```

6. **Start the FastAPI server**
```bash
docker exec -it web bash
cd /workspace
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

7. **Access the application**
- Web UI: http://localhost:8080
- FastAPI Docs: http://localhost:8000/docs
- Elasticsearch: http://localhost:9200
- Milvus: http://localhost:19530
- Minio Console: http://localhost:9001

## 💡 Usage

### Web Interface

1. **Text Search**: Enter natural language queries in the search box
2. **Image Search**: Upload or paste an image to find similar frames
3. **Temporal Search**: Toggle "Temporal Mode" and provide 2-3 sequential queries
4. **Model Selection**: Choose specific retrieval methods (CLIP, BEiT3, SigLIP2, OCR, ASR, etc.)
5. **Result Exploration**: 
   - Click thumbnails to view full frames
   - Click video names to browse all frames from that video
   - Use chat interface for query refinement

### API Endpoints

#### Search (General Mode)
```bash
curl -X POST http://localhost:8000/api/search-new \
  -H "Content-Type: application/json" \
  -d '{
    "queries": ["person opening door", null, null],
    "OCR": [null, null, null],
    "ASR": null,
    "ClipH14": [true, false, false],
    "ClipBigg14": [true, false, false],
    "Beit3": [true, false, false],
    "SigLip2": [true, false, false],
    "ImageCap": [false, false, false],
    "GoogleSearch": [false, false, false],
    "is_temporal": false,
    "use_trans": true
  }'
```

#### Search (Temporal Mode)
```bash
curl -X POST http://localhost:8000/api/search-new \
  -H "Content-Type: application/json" \
  -d '{
    "queries": ["person picking up keys", "walking to door", "opening door"],
    "OCR": [null, null, null],
    "ASR": null,
    "ClipH14": [true, true, true],
    "ClipBigg14": [true, true, true],
    "Beit3": [false, false, false],
    "SigLip2": [true, true, true],
    "ImageCap": [false, false, false],
    "GoogleSearch": [false, false, false],
    "is_temporal": true,
    "use_trans": true
  }'
```

#### Image Search
```bash
curl -X POST http://localhost:8000/api/image-search \
  -H "Content-Type: application/json" \
  -d '{
    "image_id": "12345",
    "model_name": "siglip2",
    "topk": 100
  }'
```

## 🛠️ Tech Stack

### Backend
- **FastAPI**: High-performance web framework
- **PyTorch**: Deep learning framework for VLMs
- **Milvus**: Purpose-built vector database for similarity search
- **Elasticsearch**: Full-text search engine for OCR/ASR/captions
- **Cohere**: Reranking API for result refinement

### Frontend
- **Vanilla JavaScript**: Lightweight, responsive UI
- **WebSocket**: Real-time chat communication (Node.js)
- **Nginx**: Reverse proxy and static file serving

### Vision-Language Models
- **CLIP** (OpenAI/OpenCLIP): Contrastive learning for text-image matching
- **BEiT-3** (Microsoft): Masked data modeling for fine-grained understanding
- **SigLIP2** (Google): Improved semantic understanding and localization
- **Gemini 2.5**: LLM for query expansion and image captioning

### Infrastructure
- **Docker Compose**: Multi-container orchestration
- **MinIO**: S3-compatible object storage for Milvus
- **etcd**: Distributed configuration for Milvus

## 📊 Performance

Evaluated on the **2025 Ho Chi Minh City AI Challenge** benchmark:
- Strong performance on long, context-dependent queries
- Efficient temporal event retrieval with ordering constraints
- Practical scalability and responsiveness in real-world settings
- Adaptive fusion balancing ranking quality and latency

## 📁 Project Structure

```
.
├── app/
│   ├── config/              # Configuration and model setup
│   ├── elastic_search/      # Elasticsearch indexing and search
│   ├── generate/            # LLM-based query expansion (Gemini)
│   ├── rerank/              # Cohere reranking
│   ├── result/              # Search managers and result processing
│   ├── retrieve/            # Retrieval modules (CLIP, BEiT3, etc.)
│   ├── utils/               # Utility functions
│   └── vector_database/     # Milvus indexing and management
├── data/                    # Data directory (gitignored)
│   ├── keyframe/            # Video keyframes
│   ├── video/               # Original videos
│   ├── index/               # Pre-computed embeddings
│   ├── metadata/            # Video metadata
│   └── URL/                 # Video URLs and info
├── template/                # Web UI frontend
│   ├── css/                 # Stylesheets
│   ├── js/                  # JavaScript modules
│   └── index.html           # Main HTML
├── realtime/                # Node.js WebSocket server for chat
├── nginx/                   # Nginx configuration
├── docker-compose.yml       # Docker services definition
├── main.py                  # FastAPI application entry point
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## 🔧 Configuration

### TopK Settings
Configure retrieval depth in `.env`:
```bash
TOPK_NORMAL=200              # General search with multiple methods
TOPK_NORMAL_SINGLE_METHOD=200 # General search with single method
TOPK_TEMPORAL=200            # Temporal search
TOPK_PREV=250                # Previous frame context window
TOPK_IS=200                  # Image search
```

### Model Weights
Place model weights in appropriate directories or configure paths in `app/config/weight_configs.py`.

## 🐛 Troubleshooting

### Common Issues

1. **Out of Memory (OOM)**
   - Reduce batch sizes in model configs
   - Use CPU for some models (less accurate but more stable)
   - Increase Docker memory limit

2. **Elasticsearch connection refused**
   ```bash
   docker-compose restart elasticsearch
   curl http://localhost:9200/_cluster/health
   ```

3. **Milvus connection error**
   ```bash
   docker-compose restart etcd minio milvus
   docker logs milvus
   ```

4. **Empty search results**
   - Verify data is indexed: Check Milvus collections and Elasticsearch indices
   - Check logs: `docker-compose logs web`

## 📚 Citation

If you use this work in your research, please cite:

```bibtex
@inproceedings{ngo2025optimization,
  title={An Optimization-Driven Fusion Framework of Vision-Language Foundation Models for Large-Scale Video Retrieval},
  author={Ngo, Minh Tri and Dang, Hieu Trung and Pham, Hoang Trong and Nguyen, Dinh Khoi and Quyen, Nguyen Huu and Duy, Phan The},
  booktitle={Proceedings of the 14th International Symposium on Information and Communication Technology (SOICT 2025)},
  year={2025},
  organization={Springer}
}
```

## 👥 Team

**W1-NaiveNotNice** from Information Security Laboratory, University of Information Technology, Vietnam National University Ho Chi Minh City

- Minh Tri Ngo
- Hieu Trung Dang
- Hoang Trong Pham
- Dinh Khoi Nguyen
- Nguyen Huu Quyen (Advisor)
- Phan The Duy (Advisor)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- The organizers of the 2025 Ho Chi Minh City AI Challenge
- OpenAI, Microsoft, Google for the pre-trained VLMs (CLIP, BEiT-3, SigLIP2)
- Milvus and Elasticsearch communities for excellent documentation
- All contributors and supporters

## 📞 Contact

For questions or collaboration opportunities, please contact:
- 📧 Email: {23521640,23521672,23521665,23520774}@gm.uit.edu.vn
- 🔗 GitHub: [Video-Retrieval-System](https://github.com/NgDinhKhoi0709/Video-Retrieval-System)

---

**⭐ Star this repository if you find it helpful!**
