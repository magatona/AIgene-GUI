"""
Test for WordPressPublisher.upload_image() method implementation
"""
import os
import sys
from unittest.mock import Mock, patch, MagicMock
from io import BytesIO

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from publishers.wordpress_publisher import WordPressPublisher


def test_upload_image_success():
    """Test successful image upload"""
    print("\n=== Test 1: Successful Image Upload ===")
    
    # Mock environment variables
    with patch.dict(os.environ, {
        'WORDPRESS_URL': 'https://example.com',
        'WORDPRESS_USERNAME': 'testuser',
        'WORDPRESS_APP_PASSWORD': 'testpass'
    }):
        # Mock requests.get for _get_current_user_id
        with patch('requests.get') as mock_get:
            mock_get_response = Mock()
            mock_get_response.status_code = 200
            mock_get_response.json.return_value = {'id': 1}
            mock_get.return_value = mock_get_response
            
            # Create publisher instance
            publisher = WordPressPublisher()
        
        # Mock the requests.post call
        with patch('requests.post') as mock_post:
            # Mock successful upload response (first call) and alt text update (second call)
            upload_response = Mock()
            upload_response.status_code = 201
            upload_response.json.return_value = {
                'id': 123,
                'source_url': 'https://example.com/wp-content/uploads/2025/10/test-image.png'
            }
            
            alt_text_response = Mock()
            alt_text_response.status_code = 200
            alt_text_response.json.return_value = {'id': 123}
            
            # Return different responses for each call
            mock_post.side_effect = [upload_response, alt_text_response]
            
            # Test data
            test_image_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'  # Fake PNG header
            test_filename = 'test-image.png'
            test_alt_text = 'Test Image Description'
            
            # Call upload_image
            result_url = publisher.upload_image(test_image_data, test_filename, test_alt_text)
            
            # Verify result
            assert result_url == 'https://example.com/wp-content/uploads/2025/10/test-image.png'
            print(f"✅ Upload successful: {result_url}")
            
            # Verify the API was called correctly
            assert mock_post.called
            assert mock_post.call_count == 2  # Upload + alt text update
            first_call_args = mock_post.call_args_list[0]
            assert 'media' in first_call_args[0][0]  # URL contains 'media'
            assert first_call_args[1]['timeout'] == 60
            print("✅ API called with correct parameters")


def test_upload_image_failure():
    """Test failed image upload"""
    print("\n=== Test 2: Failed Image Upload ===")
    
    with patch.dict(os.environ, {
        'WORDPRESS_URL': 'https://example.com',
        'WORDPRESS_USERNAME': 'testuser',
        'WORDPRESS_APP_PASSWORD': 'testpass'
    }):
        with patch('requests.get') as mock_get:
            mock_get_response = Mock()
            mock_get_response.status_code = 200
            mock_get_response.json.return_value = {'id': 1}
            mock_get.return_value = mock_get_response
            publisher = WordPressPublisher()
        
        with patch('requests.post') as mock_post:
            # Mock failed upload response
            mock_response = Mock()
            mock_response.status_code = 403
            mock_response.text = 'Forbidden'
            mock_post.return_value = mock_response
            
            test_image_data = b'\x89PNG\r\n\x1a\n'
            test_filename = 'test-image.png'
            test_alt_text = 'Test Image'
            
            result_url = publisher.upload_image(test_image_data, test_filename, test_alt_text)
            
            # Verify None is returned on failure
            assert result_url is None
            print("✅ Correctly returned None on upload failure")


def test_upload_image_exception():
    """Test exception handling during upload"""
    print("\n=== Test 3: Exception Handling ===")
    
    with patch.dict(os.environ, {
        'WORDPRESS_URL': 'https://example.com',
        'WORDPRESS_USERNAME': 'testuser',
        'WORDPRESS_APP_PASSWORD': 'testpass'
    }):
        with patch('requests.get') as mock_get:
            mock_get_response = Mock()
            mock_get_response.status_code = 200
            mock_get_response.json.return_value = {'id': 1}
            mock_get.return_value = mock_get_response
            publisher = WordPressPublisher()
        
        with patch('requests.post') as mock_post:
            # Mock exception
            mock_post.side_effect = Exception("Network error")
            
            test_image_data = b'\x89PNG\r\n\x1a\n'
            test_filename = 'test-image.png'
            test_alt_text = 'Test Image'
            
            result_url = publisher.upload_image(test_image_data, test_filename, test_alt_text)
            
            # Verify None is returned on exception
            assert result_url is None
            print("✅ Correctly handled exception and returned None")


def test_upload_image_api_endpoint():
    """Test that correct API endpoint is used"""
    print("\n=== Test 4: API Endpoint Verification ===")
    
    with patch.dict(os.environ, {
        'WORDPRESS_URL': 'https://example.com',
        'WORDPRESS_USERNAME': 'testuser',
        'WORDPRESS_APP_PASSWORD': 'testpass'
    }):
        with patch('requests.get') as mock_get:
            mock_get_response = Mock()
            mock_get_response.status_code = 200
            mock_get_response.json.return_value = {'id': 1}
            mock_get.return_value = mock_get_response
            publisher = WordPressPublisher()
        
        with patch('requests.post') as mock_post:
            mock_response = Mock()
            mock_response.status_code = 201
            mock_response.json.return_value = {
                'id': 123,
                'source_url': 'https://example.com/image.png'
            }
            mock_post.return_value = mock_response
            
            test_image_data = b'\x89PNG'
            publisher.upload_image(test_image_data, 'test.png', 'Test')
            
            # Verify the endpoint
            called_url = mock_post.call_args[0][0]
            assert 'wp-json/wp/v2/media' in called_url
            print(f"✅ Correct API endpoint used: {called_url}")


if __name__ == '__main__':
    print("Testing WordPressPublisher.upload_image() implementation...")
    
    try:
        test_upload_image_success()
        test_upload_image_failure()
        test_upload_image_exception()
        test_upload_image_api_endpoint()
        
        print("\n" + "="*60)
        print("✅ All tests passed!")
        print("="*60)
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
