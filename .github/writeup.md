## 1.读取压缩包中的内容
使用pandas库和zipfile库读取
除去'item_id', 'user_id'两列
令y=deal_probability，x=其余列

## 2.混合类型数据表的处理（使用ColumnTransformer处理）
1. 类别列——独热编码（param_2和param_3的缺失值太多，直接不做考虑）
2. 日期时间型——提取时间特征+标准化（观察发现所有的activation_date都是在2017.3之内，故只需提取day的时间特征）
3. 数值列——标准化（StandardScaler）
4. 文本类——TF-IDF处理（需注意tfidf不能同时处理两列数据，不然会报错😭，应在preprocessor中每列分别设置一行/手动合并两列）+标准化处理（因为TF-IDF得到的是稀疏矩阵，为了不破坏稀疏性，需设置with_mean=False，使其只做缩放而不做中心化）
5. 缺失值——类别列选择众数，数值列选择中值，文本列填充‘ ’

## 3.模型选择
鉴于本题是回归问题且数据量较大，选择LinearRegression模型(想用SGDRegressor的，但不知道为什么rmse很高，看看之后能不能再优化吧)
（鉴于本题庞大的数据量+回归问题，故选择SGDRegressor模型进行处理
但鉴于SGDRegressor对特征的尺度非常敏感，需仔细控制每种数据的尺度，不然rmse一不小心就会飙到十几亿（别问我怎么知道的😂））