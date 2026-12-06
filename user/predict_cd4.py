import os
import joblib
import pandas as pd
import xgboost as xgb
from keras.src.utils import pad_sequences
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.preprocessing.text import Tokenizer

_MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model')
def _train():

    # 1. 数据预处理
    data = pd.read_csv('training_data.csv')

    # 清洗数据：将 NaN 替换为特殊标记，并确保两列都是字符串类型
    data['PR Seq'] = data['PR Seq'].fillna('N')
    data['RT Seq'] = data['RT Seq'].fillna('N')
    data['PR Seq'] = data['PR Seq'].astype(str)
    data['RT Seq'] = data['RT Seq'].astype(str)

    # 合并文本列进行tokenizer的fit_on_texts操作
    texts = data['PR Seq'] + ' ' + data['RT Seq']

    # # 设置最大序列长度
    max_sequence_length = 1000  # 根据实际情况调整

    tokenizer = Tokenizer(lower=True, char_level=True)  # 考虑字符级别的编码
    tokenizer.fit_on_texts(texts)

    sequences = tokenizer.texts_to_sequences(texts)
    padded_sequences = pad_sequences(sequences, maxlen=max_sequence_length, padding='post', truncating='post')

    # 转换目标变量
    scaler_virus_load = MinMaxScaler()
    scaler_cd4_count = MinMaxScaler()
    virus_load_scaled = scaler_virus_load.fit_transform(data[['VL-t0']].values)
    cd4_count_scaled = scaler_cd4_count.fit_transform(data[['CD4-t0']].values)
    y=cd4_count_scaled

    # 划分数据集
    X_train, X_val, y_train, y_val = train_test_split(padded_sequences, y, test_size=0.2, random_state=42)

    # 读取用户数据集
    test_data = pd.read_csv('test_data.csv')

    # 对测试集中的核苷酸序列进行与训练集相同的编码处理
    test_sequences = tokenizer.texts_to_sequences(test_data['PR Seq'] + test_data['RT Seq'])
    test_padded_sequences = pad_sequences(test_sequences, maxlen=max_sequence_length, padding='post')


    # 初始化XGBoost的Gradient Boosting模型
    model1 = xgb.XGBRegressor(max_depth=3, learning_rate=0.1, n_estimators=100, silent=True, objective='reg:linear')

    # 训练模型
    model1.fit(X_train, y_train, eval_set=[(X_val, y_val)], eval_metric='rmse', verbose=True)
    joblib.dump(model1, 'path_to_saved_model.pkl')
    joblib.dump(tokenizer, 'path_to_saved_tokenizer.pkl')
    joblib.dump(scaler_cd4_count, 'path_to_saved_scaler.pkl')
    # 进行预测
    y_pred = model1.predict(test_padded_sequences)
    print(y_pred)
    predicted_cd4_count = scaler_cd4_count.inverse_transform(y_pred.reshape(-1, 1))
    # 输出模型的mae
    print(predicted_cd4_count)


if __name__ == '__main__':
    _train()

# predict_virus.py


def cd4_prediction(csv_file_path):

    # 加载数据
    new_data = pd.read_csv(csv_file_path)  # 直接从传入的路径加载CSV数据
    # 清洗数据：将 NaN 替换为特殊标记，并确保两列都是字符串类型
    new_data['PR Seq'] = new_data['PR Seq'].fillna('N')
    new_data['RT Seq'] = new_data['RT Seq'].fillna('N')
    new_data['PR Seq'] = new_data['PR Seq'].astype(str)
    new_data['RT Seq'] = new_data['RT Seq'].astype(str)
    # 加载Tokenizer对象
    tokenizer = joblib.load(os.path.join(_MODEL_DIR, 'path_to_saved_tokenizer.pkl'))

    # 加载CD4计数的scaler对象
    cd4_scaler = joblib.load(os.path.join(_MODEL_DIR, 'path_to_saved_scaler.pkl'))

    # 设置最大序列长度
    max_sequence_length = 1000

    # 数据预处理
    new_texts = new_data['PR Seq'] + ' ' + new_data['RT Seq']
    new_sequences = tokenizer.texts_to_sequences(new_texts)
    new_padded_sequences = pad_sequences(new_sequences, maxlen=max_sequence_length, padding='post', truncating='post')

    # 加载之前训练的模型
    model = joblib.load(os.path.join(_MODEL_DIR, 'path_to_saved_model.pkl'))

    # 进行预测
    y_pred = model.predict(new_padded_sequences)
    predicted_cd4_count = cd4_scaler.inverse_transform(y_pred.reshape(-1, 1))

    return predicted_cd4_count

