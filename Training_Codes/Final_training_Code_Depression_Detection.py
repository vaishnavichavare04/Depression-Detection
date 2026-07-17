
import pandas as pd
import re
import nltk
import matplotlib.pyplot as plt
from nltk.corpus import stopwords
from wordcloud import WordCloud
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.utils import resample
import pickle

# ------------------ Download Stopwords ------------------
nltk.download('stopwords')
stop_words = set(stopwords.words('english'))

# ------------------ Text Preprocessing ------------------
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-z\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = " ".join([w for w in text.split() if w not in stop_words])
    return text

# ------------------ 1️⃣ Read Dataset ------------------
df = pd.read_csv("Preprocessed_Dataset.csv")
df['text'] = df['text'].astype(str)
df['label'] = df['label'].astype(int)

print("Original Dataset Shape:", df.shape)
print(df['label'].value_counts())

# ------------------ 2️⃣ Downsampling (Balance Data) ------------------
df_majority = df[df['label'] == df['label'].value_counts().idxmax()]
df_minority = df[df['label'] == df['label'].value_counts().idxmin()]

df_majority_downsampled = resample(
    df_majority,
    replace=False,
    n_samples=len(df_minority),
    random_state=42
)

df_balanced = pd.concat([df_majority_downsampled, df_minority]).sample(frac=1, random_state=42)

print("\nBalanced Dataset Shape:", df_balanced.shape)
print(df_balanced['label'].value_counts())

# ------------------ 3️⃣ Apply Preprocessing ------------------
df_balanced['clean_text'] = df_balanced['text'].apply(preprocess_text)

# ------------------ 4️⃣ Visualization ------------------
df_balanced['label'].value_counts().plot(kind='bar', title="Balanced Label Distribution")
plt.xlabel("0 = No Depression | 1 = Depression")
plt.ylabel("Count")
plt.show()

depressed_text = " ".join(df_balanced[df_balanced['label'] == 1]['clean_text'])
wc = WordCloud(width=800, height=400, background_color="white").generate(depressed_text)
plt.imshow(wc)
plt.axis("off")
plt.title("WordCloud - Depressed Texts")
plt.show()

# ------------------ 5️⃣ Train-Test Split ------------------
X = df_balanced['clean_text']
y = df_balanced['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ------------------ 6️⃣ TF-IDF Feature Extraction ------------------
tfidf = TfidfVectorizer(max_features=500, ngram_range=(1,2))
X_train_tfidf = tfidf.fit_transform(X_train)
X_test_tfidf  = tfidf.transform(X_test)

# ------------------ 7️⃣ Random Forest Training ------------------
rf_model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_train_tfidf, y_train)

# ------------------ 8️⃣ Evaluation ------------------
y_pred = rf_model.predict(X_test_tfidf)
print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))

# ------------------ 9️⃣ Save Pickles ------------------
pickle.dump(tfidf, open("tfidf.pkl", "wb"))
pickle.dump(rf_model, open("depression_rf_model.pkl", "wb"))
print("\nModel & TF-IDF saved successfully")