# CLIP Demo

Demo này minh họa lộ trình từ supervised learning, contrastive learning đến CLIP-style image-language learning và zero-shot image classification.

## Nội dung

| Notebook | Mục tiêu |
| --- | --- |
| `01_Supervised_and_Contrastive.ipynb` | So sánh supervised learning và self-supervised contrastive learning trên bài toán phân loại ảnh. Notebook gồm CNN/VGG, contrastive augmentation, contrastive loss, t-SNE embedding visualization và linear probing. |
| `02_Contrastive_Image_Language.ipynb` | Xây dựng mô hình CLIP đơn giản từ đầu với image encoder ResNet50, text encoder DistilBERT, projection head chung và contrastive loss cho image-text pairs. |
| `03. CLIP_ZeroShort_CLS.ipynb` | Dùng pretrained OpenAI CLIP `ViT-L/14` để zero-shot classify ảnh trong thư mục `Image/` bằng text prompts. |

## Cấu trúc thư mục

```text
CLIP-Demo/
├── 01_Supervised_and_Contrastive.ipynb
├── 02_Contrastive_Image_Language.ipynb
├── 03. CLIP_ZeroShort_CLS.ipynb
└── Image/
    ├── airplane.jpg
    ├── beach.jpg
    ├── bicycle.jpg
    ├── bird.jpg
    ├── boat.jpg
    ├── burger.jpg
    ├── car.jpg
    ├── cat.jpg
    ├── city.jpg
    ├── dog.jpg
    ├── flower.jpg
    ├── forest.jpg
    ├── laptop.jpg
    ├── mountain.jpg
    ├── phone.jpg
    └── pizza.jpg
```

## Cài đặt

Khuyến nghị chạy bằng Google Colab hoặc môi trường Python có GPU.

Các thư viện chính:

```bash
pip install torch torchvision numpy matplotlib tqdm scikit-learn pillow
pip install datasets transformers huggingface_hub
pip install git+https://github.com/openai/CLIP.git
pip install seaborn pandas
```

Nếu chỉ chạy notebook `03. CLIP_ZeroShort_CLS.ipynb`, cần tối thiểu:

```bash
pip install torch torchvision pillow matplotlib seaborn pandas
pip install git+https://github.com/openai/CLIP.git
```

## Cách chạy

### 1. Supervised và contrastive learning

Mở:

```text
01_Supervised_and_Contrastive.ipynb
```

Notebook này tải dataset qua `torchvision`, train mô hình supervised, train mô hình contrastive, visualize embeddings bằng t-SNE, sau đó đánh giá contrastive encoder bằng linear probing:

```python
linear_classifier = nn.Linear(512, num_classes)
```

### 2. CLIP từ đầu

Mở:

```text
02_Contrastive_Image_Language.ipynb
```

Mô hình gồm:

```text
ImageEncoder: ResNet50 -> Linear(2048, 512)
TextEncoder: DistilBERT CLS -> Linear(768, 512)
CLIP loss: image-text contrastive cross entropy
```

Notebook dùng dataset Flickr30k từ Hugging Face:

```python
load_dataset("nlphuji/flickr30k", split="test")
```

Nếu chạy trên Colab, hãy đăng nhập Hugging Face bằng token của bạn khi cần. Không nên hard-code token cá nhân trực tiếp trong notebook.

### 3. Zero-shot classification bằng pretrained CLIP

Mở:

```text
03. CLIP_ZeroShort_CLS.ipynb
```

Notebook load model:

```python
MODEL_NAME = "ViT-L/14"
model, preprocess = clip.load(MODEL_NAME, device=DEVICE)
```

Sau đó tạo prompt cho 16 class trong thư mục `Image/`, encode text và image vào cùng embedding space, rồi tính similarity:

```python
logits = 100.0 * image_features @ text_features.T
```

Kết quả gồm bảng top-k prediction, heatmap xác suất và visualization ảnh kèm dự đoán.

## Ghi chú

- `02_Contrastive_Image_Language.ipynb` là mô hình CLIP educational, không phải pretrained OpenAI CLIP.
- `03. CLIP_ZeroShort_CLS.ipynb` dùng pretrained OpenAI CLIP nên có thể chạy zero-shot mà không cần train lại.
- Với `ViT-L/14`, embedding ảnh và text có kích thước 768 chiều.
- Một số notebook có thể tải dataset/model từ internet, nên lần chạy đầu tiên sẽ mất thời gian hơn.

## Giảm diff Git cho notebook

Repo có script dọn notebook để tránh diff lớn do output, execution count và widget metadata từ Colab/Jupyter.

Chạy trước khi commit hoặc push:

```bash
python3 scripts/clean_notebooks.py CLIP-Demo
```

Kiểm tra notebook nào sẽ bị dọn mà chưa ghi file:

```bash
python3 scripts/clean_notebooks.py --check CLIP-Demo
```

Script này:

- xóa `outputs`
- đưa `execution_count` về `null`
- xóa `metadata.widgets`
- xóa `colab.referenced_widgets`, `base_uri`, `height`, `outputId`

Script không sửa nội dung code trong cell.
