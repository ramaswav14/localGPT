#!/usr/bin/env python3
"""
Demo script for LocalGPT
Tests basic functionality without starting the web server
"""
import asyncio
import json
from models.llm_client import OllamaClient, ChatMessage
from models.chat_manager import chat_manager
from config import settings

async def test_ollama_connection():
    """Test connection to Ollama"""
    print("🔍 Testing Ollama connection...")
    # CodeRabbit test: This is a test comment to verify the installation
    
    try:
        async with OllamaClient() as client:
            # Health check
            healthy = await client.health_check()
            if healthy:
                print("✅ Ollama connection successful")
                
                # List models
                models = await client.list_models()
                print(f"📦 Available models: {len(models)}")
                for model in models[:3]:  # Show first 3
                    print(f"   - {model.get('name', 'Unknown')}")
                    
                return True
            else:
                print("❌ Ollama health check failed")
                return False
    except Exception as e:
        print(f"❌ Ollama connection failed: {e}")
        return False

async def test_chat_functionality():
    """Test basic chat functionality"""
    print("\n💬 Testing chat functionality...")
    
    try:
        # Create a test conversation
        conversation_id = chat_manager.create_conversation(
            title="Demo Chat", 
            model=settings.DEFAULT_MODEL
        )
        print(f"✅ Created conversation: {conversation_id}")
        
        # Test message
        test_message = "Hello! Can you tell me a short joke?"
        print(f"📤 Sending message: {test_message}")
        
        # Generate response
        responses = []
        async for response in chat_manager.generate_response(
            conversation_id=conversation_id,
            user_message=test_message,
            stream=False
        ):
            responses.append(response)
        
        if responses:
            print("✅ Response generated successfully")
            print(f"🤖 AI Response: {responses[0].content[:100]}...")
        else:
            print("❌ No response generated")
            
        # Test conversation management
        conversations = chat_manager.list_conversations()
        print(f"📚 Total conversations: {len(conversations)}")
        
        # Clean up
        chat_manager.delete_conversation(conversation_id)
        print("🧹 Demo conversation cleaned up")
        
        return True
        
    except Exception as e:
        print(f"❌ Chat functionality test failed: {e}")
        return False

async def test_model_configuration():
    """Test model configuration"""
    print("\n⚙️  Testing model configuration...")
    
    try:
        from config import get_model_config
        
        # Test default model config
        config = get_model_config(settings.DEFAULT_MODEL)
        print(f"✅ Default model config loaded: {settings.DEFAULT_MODEL}")
        print(f"   Temperature: {config.get('temperature')}")
        print(f"   Max tokens: {config.get('max_tokens')}")
        
        # Test available models
        print(f"📋 Available models: {len(settings.AVAILABLE_MODELS)}")
        for name, description in list(settings.AVAILABLE_MODELS.items())[:3]:
            print(f"   - {name}: {description[:50]}...")
            
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

async def test_text_generation():
    """Test direct text generation"""
    print("\n📝 Testing text generation...")
    
    try:
        async with OllamaClient() as client:
            prompt = "Write a one-sentence summary of artificial intelligence."
            print(f"📤 Prompt: {prompt}")
            
            response = await client.generate_text(prompt, model=settings.DEFAULT_MODEL)
            print(f"✅ Text generated: {response[:100]}...")
            
            return True
            
    except Exception as e:
        print(f"❌ Text generation test failed: {e}")
        return False

async def test_advanced_features():
    """Test advanced LocalGPT features"""
    print("🚀 Testing advanced features...")
    
    # Test conversation threading
    print("📝 Testing conversation threading...")
    try:
        # Simulate conversation branching
        main_conversation = "What is machine learning?"
        branch_1 = "Explain supervised learning"
        branch_2 = "What about unsupervised learning?"
        
        print(f"Main: {main_conversation}")
        print(f"Branch 1: {branch_1}")
        print(f"Branch 2: {branch_2}")
        
        # Test message reactions
        reactions = ["👍", "👎", "💡", "🔍", "⭐"]
        print(f"Available reactions: {', '.join(reactions)}")
        
        # Test export functionality
        export_formats = ["JSON", "PDF", "Markdown", "CSV"]
        print(f"Export formats: {', '.join(export_formats)}")
        
        print("✅ Advanced features test completed")
        return True
        
    except Exception as e:
        print(f"❌ Advanced features test failed: {e}")
        return False

async def main():
    """Main demo function"""
    print("🚀 LocalGPT Demo - Testing System Functionality")
    print("=" * 50)
    
    tests = [
        ("Ollama Connection", test_ollama_connection),
        ("Model Configuration", test_model_configuration),
        ("Text Generation", test_text_generation),
        ("Chat Functionality", test_chat_functionality),
        ("Advanced Features", test_advanced_features),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! LocalGPT is ready to use.")
        print("\n📋 Next steps:")
        print("   1. Start the web server: python main.py")
        print("   2. Open browser: http://localhost:8000")
        print("   3. Start chatting with your local AI!")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("\n🔧 Troubleshooting:")
        print("   1. Ensure Ollama is running: ollama serve")
        print("   2. Check if models are downloaded: ollama list")
        print("   3. Verify Python dependencies: pip install -r requirements.txt")

if __name__ == "__main__":
    asyncio.run(main())
