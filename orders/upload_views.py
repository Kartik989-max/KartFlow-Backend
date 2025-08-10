from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
import cloudinary.uploader
import json

class ImageUploadView(APIView):
    """
    Handle image uploads to Cloudinary
    """
    def post(self, request):
        try:
            # Get the uploaded file
            image_file = request.FILES.get('image')
            
            if not image_file:
                return Response({
                    'error': 'No image file provided'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Upload to Cloudinary
            upload_result = cloudinary.uploader.upload(
                image_file,
                folder="kartflow/products",  # Organize uploads in folders
                transformation=[
                    {'width': 800, 'height': 600, 'crop': 'fill'},  # Resize and crop
                    {'quality': 'auto'},  # Auto optimize quality
                    {'fetch_format': 'auto'}  # Auto format (WebP, etc.)
                ]
            )
            
            return Response({
                'success': True,
                'image_url': upload_result['secure_url'],
                'public_id': upload_result['public_id'],
                'width': upload_result['width'],
                'height': upload_result['height']
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Upload failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class BulkImageUploadView(APIView):
    """
    Handle multiple image uploads at once
    """
    def post(self, request):
        try:
            uploaded_images = []
            errors = []
            
            for key, file in request.FILES.items():
                try:
                    upload_result = cloudinary.uploader.upload(
                        file,
                        folder="kartflow/products",
                        transformation=[
                            {'width': 800, 'height': 600, 'crop': 'fill'},
                            {'quality': 'auto'},
                            {'fetch_format': 'auto'}
                        ]
                    )
                    
                    uploaded_images.append({
                        'filename': file.name,
                        'image_url': upload_result['secure_url'],
                        'public_id': upload_result['public_id']
                    })
                    
                except Exception as e:
                    errors.append({
                        'filename': file.name,
                        'error': str(e)
                    })
            
            return Response({
                'success': True,
                'uploaded_images': uploaded_images,
                'errors': errors,
                'total_uploaded': len(uploaded_images),
                'total_errors': len(errors)
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Bulk upload failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
