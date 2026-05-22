"""
Generate synthetic sample dataset for training and testing.
Creates realistic plant leaf images with various augmentations.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import random

def generate_synthetic_leaf(width=224, height=224, disease='healthy'):
    """Generate a synthetic leaf image"""
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Create a base green leaf shape
    center_x, center_y = width // 2, height // 2
    leaf_color = (34, 139, 34) if disease == 'healthy' else (139, 69, 19)
    
    # Draw leaf body (ellipse)
    leaf_bbox = [center_x - 80, center_y - 100, center_x + 80, center_y + 100]
    draw.ellipse(leaf_bbox, fill=leaf_color, outline=(0, 100, 0))
    
    # Add leaf veins
    vein_color = (0, 100, 0) if disease == 'healthy' else (100, 50, 0)
    draw.line([(center_x, center_y - 100), (center_x, center_y + 100)], fill=vein_color, width=2)
    for i in range(-3, 4):
        x = center_x + i * 20
        draw.line([(x, center_y - 80), (x + 40, center_y + 80)], fill=vein_color, width=1)
    
    # Add disease symptoms
    if disease == 'early_blight':
        # Brown spots
        for _ in range(3):
            spot_x = random.randint(center_x - 60, center_x + 60)
            spot_y = random.randint(center_y - 80, center_y + 80)
            draw.ellipse([spot_x - 15, spot_y - 15, spot_x + 15, spot_y + 15],
                        fill=(139, 69, 19), outline=(100, 50, 0))
    
    elif disease == 'late_blight':
        # Water-soaked appearance
        for _ in range(5):
            spot_x = random.randint(center_x - 70, center_x + 70)
            spot_y = random.randint(center_y - 90, center_y + 90)
            draw.ellipse([spot_x - 20, spot_y - 20, spot_x + 20, spot_y + 20],
                        fill=(100, 50, 0), outline=(50, 25, 0))
    
    # Add noise and texture
    img_array = np.array(img)
    noise = np.random.normal(0, 10, img_array.shape)
    img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(img_array)
    
    # Apply slight blur and contrast enhancement
    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.2)
    
    return img


def create_sample_dataset(base_dir='data', samples_per_class=30):
    """
    Create sample dataset for training and validation
    """
    classes = ['healthy', 'early_blight', 'late_blight']
    train_ratio = 0.8
    
    print(f"Creating sample dataset in {base_dir}/")
    
    for split in ['train', 'val']:
        for disease_class in classes:
            os.makedirs(f'{base_dir}/{split}/{disease_class}', exist_ok=True)
    
    total_samples = samples_per_class
    train_samples = int(total_samples * train_ratio)
    val_samples = total_samples - train_samples
    
    for disease_class in classes:
        print(f"\nGenerating {disease_class}:")
        
        # Training images
        for i in range(train_samples):
            img = generate_synthetic_leaf(disease=disease_class)
            filepath = f'{base_dir}/train/{disease_class}/sample_{i:03d}.jpg'
            img.save(filepath)
            if (i + 1) % 10 == 0:
                print(f"  Train: {i+1}/{train_samples}")
        
        # Validation images
        for i in range(val_samples):
            img = generate_synthetic_leaf(disease=disease_class)
            filepath = f'{base_dir}/val/{disease_class}/sample_{i:03d}.jpg'
            img.save(filepath)
            if (i + 1) % 5 == 0:
                print(f"  Val: {i+1}/{val_samples}")
    
    print(f"\n✓ Dataset created successfully!")
    print(f"  Total: {total_samples * len(classes)} images")
    print(f"  Train: {train_samples * len(classes)} images")
    print(f"  Val: {val_samples * len(classes)} images")


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Generate synthetic plant disease dataset')
    parser.add_argument('--base-dir', default='data', help='Base directory for dataset')
    parser.add_argument('--samples', type=int, default=30, help='Samples per class')
    args = parser.parse_args()
    
    create_sample_dataset(args.base_dir, args.samples)
