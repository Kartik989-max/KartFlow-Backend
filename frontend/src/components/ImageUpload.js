import React, { useState } from 'react';
import {
  Box,
  Button,
  Typography,
  Paper,
  LinearProgress,
  Alert,
  Chip,
  IconButton,
  Grid
} from '@mui/material';
import {
  CloudUpload,
  Delete,
  Image as ImageIcon
} from '@mui/icons-material';
import { styled } from '@mui/material/styles';

const VisuallyHiddenInput = styled('input')({
  clip: 'rect(0 0 0 0)',
  clipPath: 'inset(50%)',
  height: 1,
  overflow: 'hidden',
  position: 'absolute',
  bottom: 0,
  left: 0,
  whiteSpace: 'nowrap',
  width: 1,
});

const ImageUpload = ({ onImageUploaded, existingImageUrl, maxFiles = 1 }) => {
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [imageUrls, setImageUrls] = useState(existingImageUrl ? [existingImageUrl] : []);

  const handleFileUpload = async (event) => {
    const files = Array.from(event.target.files);
    if (!files.length) return;

    if (files.length > maxFiles) {
      setError(`Maximum ${maxFiles} files allowed`);
      return;
    }

    setUploading(true);
    setError(null);
    setSuccess(null);
    setUploadProgress(0);

    try {
      const uploadedUrls = [];

      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const formData = new FormData();
        formData.append('image', file);

        const response = await fetch('http://127.0.0.1:8000/orders/api/upload-image/', {
          method: 'POST',
          body: formData,
        });

        const data = await response.json();

        if (data.success) {
          uploadedUrls.push(data.image_url);
          setUploadProgress(((i + 1) / files.length) * 100);
        } else {
          throw new Error(data.error || 'Upload failed');
        }
      }

      setImageUrls(prev => [...prev, ...uploadedUrls]);
      setSuccess(`Successfully uploaded ${uploadedUrls.length} image(s)`);
      
      // Call the callback function with the uploaded URLs
      if (onImageUploaded) {
        onImageUploaded(maxFiles === 1 ? uploadedUrls[0] : uploadedUrls);
      }

    } catch (err) {
      setError(err.message || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const removeImage = (indexToRemove) => {
    const newUrls = imageUrls.filter((_, index) => index !== indexToRemove);
    setImageUrls(newUrls);
    
    if (onImageUploaded) {
      onImageUploaded(maxFiles === 1 ? (newUrls[0] || null) : newUrls);
    }
  };

  return (
    <Box sx={{ width: '100%', mb: 2 }}>
      <Paper
        elevation={3}
        sx={{
          p: 3,
          background: 'linear-gradient(145deg, #f5f7fa 0%, #c3cfe2 100%)',
          border: '2px dashed #667eea',
          borderRadius: 2,
          textAlign: 'center',
          position: 'relative',
          overflow: 'hidden'
        }}
      >
        <Box
          sx={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'linear-gradient(45deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%)',
            pointerEvents: 'none'
          }}
        />
        
        <Box sx={{ position: 'relative', zIndex: 1 }}>
          <ImageIcon sx={{ fontSize: 48, color: '#667eea', mb: 2 }} />
          
          <Typography variant=\"h6\" gutterBottom sx={{ color: '#4a5568', fontWeight: 600 }}>
            Upload Product Images
          </Typography>
          
          <Typography variant=\"body2\" color=\"text.secondary\" sx={{ mb: 3 }}>
            {maxFiles === 1 
              ? 'Upload a high-quality image for your product' 
              : `Upload up to ${maxFiles} images for your product`
            }
          </Typography>

          <Button
            component=\"label\"
            variant=\"contained\"
            startIcon={<CloudUpload />}
            disabled={uploading}
            sx={{
              background: 'linear-gradient(45deg, #667eea 0%, #764ba2 100%)',
              color: 'white',
              fontWeight: 600,
              px: 3,
              py: 1.5,
              '&:hover': {
                background: 'linear-gradient(45deg, #5a67d8 0%, #6b46c1 100%)',
              }
            }}
          >
            {uploading ? 'Uploading...' : 'Choose Images'}
            <VisuallyHiddenInput
              type=\"file\"
              accept=\"image/*\"
              multiple={maxFiles > 1}
              onChange={handleFileUpload}
              disabled={uploading}
            />
          </Button>

          {uploading && (
            <Box sx={{ mt: 2, width: '100%' }}>
              <LinearProgress 
                variant=\"determinate\" 
                value={uploadProgress}
                sx={{
                  height: 8,
                  borderRadius: 4,
                  '& .MuiLinearProgress-bar': {
                    background: 'linear-gradient(45deg, #667eea 0%, #764ba2 100%)',
                  }
                }}
              />
              <Typography variant=\"caption\" sx={{ mt: 1, display: 'block' }}>
                {Math.round(uploadProgress)}% uploaded
              </Typography>
            </Box>
          )}
        </Box>
      </Paper>

      {error && (
        <Alert severity=\"error\" sx={{ mt: 2 }}>
          {error}
        </Alert>
      )}

      {success && (
        <Alert severity=\"success\" sx={{ mt: 2 }}>
          {success}
        </Alert>
      )}

      {imageUrls.length > 0 && (
        <Paper elevation={2} sx={{ mt: 2, p: 2 }}>
          <Typography variant=\"subtitle2\" gutterBottom>
            Uploaded Images:
          </Typography>
          <Grid container spacing={2}>
            {imageUrls.map((url, index) => (
              <Grid item xs={12} sm={6} md={4} key={index}>
                <Box
                  sx={{
                    position: 'relative',
                    borderRadius: 2,
                    overflow: 'hidden',
                    '&:hover .delete-button': {
                      opacity: 1
                    }
                  }}
                >
                  <img
                    src={url}
                    alt={`Uploaded ${index + 1}`}
                    style={{
                      width: '100%',
                      height: 120,
                      objectFit: 'cover',
                      borderRadius: 8
                    }}
                  />
                  <IconButton
                    className=\"delete-button\"
                    onClick={() => removeImage(index)}
                    sx={{
                      position: 'absolute',
                      top: 4,
                      right: 4,
                      backgroundColor: 'rgba(244, 67, 54, 0.8)',
                      color: 'white',
                      opacity: 0,
                      transition: 'opacity 0.2s',
                      '&:hover': {
                        backgroundColor: 'rgba(244, 67, 54, 1)',
                      }
                    }}
                    size=\"small\"
                  >
                    <Delete fontSize=\"small\" />
                  </IconButton>
                </Box>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}
    </Box>
  );
};

export default ImageUpload;
