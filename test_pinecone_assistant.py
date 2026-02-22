#!/usr/bin/env python3
"""
Test script per verificare connessione Pinecone Assistant
Prima di usare n8n, testa che tutto funzioni
"""

import requests
import json

# === CONFIGURAZIONE ===
PINECONE_API_KEY = "YOUR_PINECONE_API_KEY_HERE"  # Inserisci la tua key
ASSISTANT_NAME = "n8n-assistant"
ASSISTANT_MCP_URL = f"https://prod-1-data.ke.pinecone.io/mcp/assistants/{ASSISTANT_NAME}"

# === TEST FUNCTIONS ===

def test_assistant_query():
    """
    Test query all'Assistant Pinecone
    """
    print("\n" + "="*60)
    print("🧪 TEST 1: Query Pinecone Assistant")
    print("="*60)

    headers = {
        "Authorization": f"Bearer {PINECONE_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "messages": [
            {
                "role": "user",
                "content": "Quali sono le cause comuni di allarmi temperatura su unità HVAC BARD?"
            }
        ]
    }

    print("\n📤 Sending request to Pinecone Assistant...")
    print(f"URL: {ASSISTANT_MCP_URL}")

    try:
        response = requests.post(
            ASSISTANT_MCP_URL,
            headers=headers,
            json=payload,
            timeout=30
        )

        print(f"\n📊 Status Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("\n✅ SUCCESS! Assistant responded:")
            print("-" * 60)

            # Parse response structure
            if isinstance(data, dict):
                if 'messages' in data:
                    for msg in data['messages']:
                        print(f"\nRole: {msg.get('role', 'unknown')}")
                        print(f"Content: {msg.get('content', 'N/A')}")
                elif 'content' in data:
                    print(f"\n{data['content']}")
                else:
                    print(json.dumps(data, indent=2))
            else:
                print(data)

            print("-" * 60)
            return True

        else:
            print(f"\n❌ FAILED! Status: {response.status_code}")
            print(f"Response: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print("\n❌ TIMEOUT! Request took too long (>30s)")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


def test_assistant_with_context():
    """
    Test query con contesto specifico HVAC
    """
    print("\n" + "="*60)
    print("🧪 TEST 2: Query con Contesto Allarme HVAC")
    print("="*60)

    headers = {
        "Authorization": f"Bearer {PINECONE_API_KEY}",
        "Content-Type": "application/json"
    }

    # Simula un allarme reale
    alarm_context = """
Macchina: DFW-1-3C2-Cont-HVAC-AC-3
Allarme: High Temperature Alert
Site: DFW
Container: Cont-C2
Timestamp: 2026-01-17T20:30:00Z
Priority: High

Dati ultime 5 ore:
- 15:30 → Temp: 22°C
- 16:30 → Temp: 24°C
- 17:30 → Temp: 27°C
- 18:30 → Temp: 31°C (⚠️)
- 19:30 → Temp: 33°C (⚠️)
- 20:30 → Temp: 35°C (⚠️ ALARM)

Consulta i manuali BARD e i workorder precedenti:
1. Quali sono le cause comuni di temperature elevate per unità AC-3?
2. Quali interventi sono stati fatti in passato su macchine simili?
3. Cosa suggeriscono i manuali per questo tipo di allarme?
"""

    payload = {
        "messages": [
            {
                "role": "user",
                "content": alarm_context
            }
        ]
    }

    print("\n📤 Sending contextual query...")

    try:
        response = requests.post(
            ASSISTANT_MCP_URL,
            headers=headers,
            json=payload,
            timeout=45
        )

        print(f"\n📊 Status Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("\n✅ SUCCESS! Analisi ricevuta:")
            print("-" * 60)

            if isinstance(data, dict):
                if 'messages' in data:
                    for msg in data['messages']:
                        print(f"\n{msg.get('content', 'N/A')}")
                elif 'content' in data:
                    print(f"\n{data['content']}")
                else:
                    print(json.dumps(data, indent=2))
            else:
                print(data)

            print("-" * 60)
            return True

        else:
            print(f"\n❌ FAILED! Status: {response.status_code}")
            print(f"Response: {response.text}")
            return False

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


def check_api_key():
    """
    Verifica che API key sia configurata
    """
    if PINECONE_API_KEY == "YOUR_PINECONE_API_KEY_HERE":
        print("\n" + "="*60)
        print("⚠️  ATTENZIONE: API KEY NON CONFIGURATA")
        print("="*60)
        print("\n1. Vai su https://app.pinecone.io")
        print("2. Sidebar → API Keys")
        print("3. Copia la tua API key")
        print("4. Modifica questo file e incolla la key in PINECONE_API_KEY")
        print("\nPoi riesegui lo script.\n")
        return False
    return True


def main():
    """
    Main test suite
    """
    print("\n" + "="*60)
    print("🚀 PINECONE ASSISTANT TEST SUITE")
    print("="*60)
    print(f"\nAssistant: {ASSISTANT_NAME}")
    print(f"Endpoint: {ASSISTANT_MCP_URL}")

    # Check API key
    if not check_api_key():
        return

    # Run tests
    results = []

    # Test 1: Basic query
    results.append(("Basic Query", test_assistant_query()))

    # Test 2: Contextual query
    results.append(("Contextual Query", test_assistant_with_context()))

    # Summary
    print("\n" + "="*60)
    print("📋 TEST SUMMARY")
    print("="*60)

    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name:.<40} {status}")

    all_passed = all(result[1] for result in results)

    if all_passed:
        print("\n🎉 All tests passed! Pinecone Assistant is ready for n8n.")
        print("\nNext steps:")
        print("1. Import workflows in n8n")
        print("2. Configure credentials")
        print("3. Run setup workflow to upload manuals")
        print("4. Test main workflow\n")
    else:
        print("\n⚠️  Some tests failed. Please check:")
        print("1. API key is correct")
        print("2. Assistant 'n8n-assistant' exists in Pinecone")
        print("3. Documents are uploaded to the assistant")
        print("4. Network/proxy settings\n")


if __name__ == "__main__":
    main()
