import sys
sys.path.insert(0, '.')
from pipeline.data_prep import DataPreparation

dp = DataPreparation()
client = dp.client
collection = dp.collection

# Search specifically for Maduravoyal
results = collection.query(
    query_texts=['Maduravoyal'],
    n_results=5,
    include=['documents', 'metadatas', 'distances']
)

print('SEARCHING FOR MADURAVOYAL IN VECTOR DB:')
print('='*80)
docs = results.get('documents', [[]])[0]
distances = results.get('distances', [[]])[0]

print(f'Documents found: {len(docs)}')
print()

for i, doc in enumerate(docs, 1):
    dist = distances[i-1] if i-1 < len(distances) else 0
    print(f'\nResult {i} (Distance: {dist:.4f}):')
    print('-'*80)
    print(doc[:300])
    
    if 'GANAPATHY' in doc.upper():
        print('\n>>> CONTAINS GANAPATHY.K - CORRECT ANSWER FOUND <<<')
        # Print more of this document
        print('\nFull relevant section:')
        print(doc)
