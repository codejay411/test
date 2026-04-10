✅ PASS 1 (Basic Valid)
{
  "datasetName": "transactions",
  "informationClassification": "Confidential",
  "amount": 100
}
✅ PASS 2 (Another Valid Type)
{
  "datasetName": "payments",
  "informationClassification": "Internal Use",
  "amount": 250.75
}
✅ PASS 3 (Edge Valid Case)
{
  "datasetName": "transactions",
  "informationClassification": "Confidential",
  "amount": 0
}
❌ ❌ FAIL CASES (BEST FOR DEMO 🔥)

👉 These will:

Trigger errors
Show RCA
Highlight fields
Enable chatbot
❌ FAIL 1 (Invalid Enum 🔥 BEST DEMO)
{
  "datasetName": "transactions",
  "informationClassification": "WrongValue",
  "amount": 100
}
👉 What Happens:
❌ FAIL
🎯 Highlights informationClassification
🤖 Chat explains invalid value
❌ FAIL 2 (Negative Amount 🔥 AI + Semantic)
{
  "datasetName": "transactions",
  "informationClassification": "Confidential",
  "amount": -50
}
👉 What Happens:
❌ FAIL
🎯 Highlights amount
🤖 AI says: “amount cannot be negative”
❌ FAIL 3 (Missing Field)
{
  "informationClassification": "Confidential",
  "amount": 100
}
👉 What Happens:
❌ FAIL
Missing datasetName
RCA explains required field