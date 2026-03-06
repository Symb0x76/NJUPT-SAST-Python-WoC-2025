import pickle
import pandas as pd
import numpy as np
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, SGDRegressor
from sklearn.metrics import mean_squared_error
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.preprocessing import PolynomialFeatures
df = pd.read_csv(r"C:\Users\13646\Desktop\train.csv")
text_df = pd.read_csv(r"C:\Users\13646\Desktop\test.csv")
# df=df.drop(['item_id', 'user_id', 'param_2','param_3','image'], axis=1)
x=df.drop('deal_probability', axis=1)
y=df['deal_probability']
x['day']=pd.to_datetime(x['activation_date']).dt.day
text_df['day']=pd.to_datetime(text_df['activation_date']).dt.day
x['description']=x['description'].fillna('')
text_df['description']=text_df['description'].fillna('')
# 切分
x_train, x_test, y_train, y_test = train_test_split(
    x, y, test_size=0.2, random_state=42)

#预处理
num_col=['price', 'item_seq_number', 'image_top_1', 'day']
cat_col=['region','city','user_type','parent_category_name','category_name','param_1']
# txt_col=['title','description']

num_pipe=Pipeline([
    ("imputer", SimpleImputer(strategy="median")), 
    ('poly', PolynomialFeatures(
        degree=2,
        interaction_only=False,
        include_bias=True
    )),
    ("scaler", StandardScaler())
])
cat_pipe=Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),# 缺失值填补频数
    ("onehot", OneHotEncoder(handle_unknown="ignore"))
])
txt_pipe1=Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=10000,
        ngram_range=(1,2),
        stop_words='english',
        min_df=4,
        max_df=0.8,
    )),
    ("scaler", StandardScaler(with_mean=False))  # TF-IDF稀疏矩阵不支持均值中心化
])
txt_pipe2=Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=10000,
        ngram_range=(1,2),
        stop_words='english',
        min_df=5,
        max_df=0.8,
    )),
    ("scaler", StandardScaler(with_mean=False))  # TF-IDF稀疏矩阵不支持均值中心化
])

preprocessor=ColumnTransformer([
    ('num', num_pipe, num_col),
    ('cat', cat_pipe, cat_col),
    ('txt1', txt_pipe1, 'title'),
    ('txt2', txt_pipe2, 'description')
])

pipe=Pipeline([
    ('preprocessor', preprocessor),
    ('model', SGDRegressor(
        max_iter=3000,
        tol=1e-3,
        penalty='elasticnet',
        alpha=0.1,
        eta0=0.001,
        random_state=42
    ))
])
param_grid_ = {
    'preprocessor__num__poly__degree': [2, 3],
    'preprocessor__num__poly__interaction_only': [True, False],
    'preprocessor__num__poly__include_bias': [True, False]  
}
gs = GridSearchCV(
    estimator=pipe,
    param_grid=param_grid_,
    scoring='neg_mean_squared_error',  # 回归问题用负MSE
    cv=3,
    n_jobs=1,  # 单进程，避免内存复制
    verbose=2,
    error_score='raise',  # 出错时显示详细信息
    # refit=True
)
gs.fit(x_train, y_train)
print("最佳参数:", gs.best_params_)
print("最佳交叉验证RMSE:", np.sqrt(-gs.best_score_))

# pipe.fit(x_train, y_train)

# y_pred = pipe.predict(x_train[:100])  # 只预测前100个看看
# print(f"\n预测值分析:")
# print(f"预测值范围: [{y_pred.min():.4f}, {y_pred.max():.4f}]")
# print(f"预测值均值: {y_pred.mean():.4f}")
# print(f"预测值标准差: {y_pred.std():.4f}")

#评估
# y_pred = np.clip(gs.predict(x_test), 0, 1) 
# print("RMSE:",np.sqrt(mean_squared_error(y_test, y_pred)))

# with open(r"C:\Users\13646\Desktop\model.pkl", 'wb') as f:  # 'wb' = write binary
#     pickle.dump(gs, f)

# y_pred = np.clip(gs.predict(text_df), 0, 1) 
# ans=pd.DataFrame({
#     'item_id': text_df['item_id'],
#     'deal_probability': y_pred
# })
# print(ans)
# ans.to_csv(r"C:\Users\13646\Desktop\ans.csv", index=False)