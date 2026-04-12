# Visual Cryptography Module

import numpy as np
from PIL import Image
import os
import math
from scipy import signal

def psnr(original, contrast):
    mse = np.mean((original - contrast) ** 2)
    if mse == 0:
        return 100
    PIXEL_MAX = 255.0
    PSNR = 20 * math.log10(PIXEL_MAX / math.sqrt(mse))
    return PSNR

def normxcorr2D(image, template):
    """
    Normalized cross-correlation for 2D images
    """
    t = np.asarray(template, dtype=np.float64)
    t = t - np.mean(t)
    norm = math.sqrt(np.sum(np.square(t)))
    if norm == 0:
        raise ValueError("Norm of the input is 0")
    t = t / norm

    sum_filter = np.ones(np.shape(t))

    a = np.asarray(image, dtype=np.float64)
    aa = np.square(a)

    a_sum = signal.correlate(a, sum_filter, 'same')
    aa_sum = signal.correlate(aa, sum_filter, 'same')

    numer = signal.correlate(a, t, 'same')
    denom = np.sqrt(aa_sum - np.square(a_sum)/np.size(t))

    tol = np.sqrt(np.finfo(denom.dtype).eps)
    nxcorr = np.where(denom < tol, 0, numer/denom)

    nxcorr = np.where(np.abs(nxcorr-1.) > np.sqrt(np.finfo(nxcorr.dtype).eps), nxcorr, 0)

    return np.mean(nxcorr)

def encrypt(input_image, share_size):
    image = np.asarray(input_image, dtype=np.uint8)
    (row, col, depth) = image.shape

    # Step 1: generate random matrices B1 to B(n-1)
    B = [np.random.randint(0, 256, (row, col, depth), dtype=np.uint8)
         for _ in range(share_size - 1)]

    shares = []

    # Step 2: construct shares (chain logic)
    shares.append(B[0])  # S1 = B1

    for i in range(1, share_size - 1):
        shares.append(np.bitwise_xor(B[i-1], B[i]))  # Si = B(i-1) ^ Bi

    # Last share
    shares.append(np.bitwise_xor(B[-1], image))  # Sn = B(n-1) ^ Image

    # Convert list to numpy array (same format as before)
    shares = np.stack(shares, axis=-1)

    return shares, image

def decrypt(shares):
    result = shares[:, :, :, 0].copy()

    for i in range(1, shares.shape[3]):
        result = np.bitwise_xor(result, shares[:, :, :, i])

    output_image = Image.fromarray(result.astype(np.uint8))
    return output_image, result