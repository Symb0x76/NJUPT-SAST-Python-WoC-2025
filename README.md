# NJUPT-SAST-Python-WoC-2025

这是 NJUPT SAST 2025 年 Python 方向 WoC 仓库。

点击 [这里](https://njupt-sast.feishu.cn/wiki/GS5Vw6IDNiieVIkcf9MczzHInVf) 查看题目详情和提交要求。

### Multi-Task Learning: Image Restoration & ClassificationAn implementation of a shared-encoder multi-task model (dubbed Ulikenet) designed to simultaneously denoise images and classify labels from the CIFAR-10 dataset using PyTorch.  
## 🚀 Overview  
This project addresses two tasks through a unified architecture:Image Restoration: A U-Net style decoder that reconstructs clean images from inputs corrupted with Gaussian noise.Image Classification: A multi-scale classification head that leverages features from multiple stages of the encoder to categorize images into 10 classes.  
## 🏗️ Architecture  
The model utilizes a shared ResNet-based encoder to extract features, followed by task-specific branches:Encoder: Consists of Residual Blocks (ResBlock) and a Convolutional Block Attention Module (CBAM) to refine high-level features.Restoration Head: Uses Transposed Convolutions with skip connections (Residual connections) from the encoder to preserve spatial detail.Classification Head: Employs Multi-Scale Feature Fusion, concatenating pooled features from intermediate stages ($128, 256, 512$ channels) to provide the classifier with a richer representation.  

### 📊 Loss Function  
We utilize a weighted MergeLoss to balance the two objectives:  $L_{total} = \lambda_{MSE} \cdot L_{MSE} + \lambda_{CE} \cdot L_{CE}$ Where $\lambda_{MSE}$ 
is typically set to $500$ and $\lambda_{CE}$ to $1$ to account for the scale difference between pixel-wise reconstruction and cross-entropy.  
    
## 📈 Recent Optimizations   
Feature Fusion: Added concatenation of intermediate feature maps to the classification head to prevent spatial information loss.  
Weighted Loss: Implemented a customizable MergeLoss module for easier hyperparameter tuning.  

