
from torch.utils.data import DataLoader
from Final_project.src.utils import TextDataset
from Final_project.src.train_test_split import split
from Final_project.src.dataprep import load_data
from Final_project.src.encoder import EmbeddingEncode



data = "data/feedback_prep.csv"

df = load_data(data)
X_train, X_test, y_train, y_test = split(df, random_state=42)
X_train, X_test, y_train, y_test = X_train.reset_index(), X_test.reset_index(), y_train.reset_index(), y_test.reset_index()
X_train, X_test = X_train.iloc[:, 1], X_test.iloc[:, 1]
print(X_train)
dataset = TextDataset(X_train)
print(dataset)
dataloader = DataLoader(dataset, batch_size=100, shuffle=False)
for batch in dataloader:
    print(batch)
    output = EmbeddingEncode(batch)
    print(output)

