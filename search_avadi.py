import sys
sys.path.insert(0, '.')
from pipeline.data_prep import DataPreparation

dp = DataPreparation()
collection = dp.collection

# Search for Avadi
results = collection.query(
    query_texts=['Avadi'],
    n_results=10,
    include=['documents']
)

print('SEARCHING FOR AVADI IN VECTOR DB:')
print('='*80)
docs = results.get('documents', [[]])[0]

avadi_found = False
for i, doc in enumerate(docs, 1):
    if 'Avadi' in doc or 'AVADI' in doc:
        avadi_found = True
        print(f'\nResult {i}: CONTAINS AVADI')
        print('-'*80)
        print(doc)
        break

if not avadi_found:
    print('\nNo direct "Avadi" found in top 10 results.')
    print('\nFirst 3 retrieved chunks:')
    for i, doc in enumerate(docs[:3], 1):
        print(f'\nResult {i}:')
        print(doc[:300])
