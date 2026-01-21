"""
퀀트 주가 예측 시스템 - LSTM 모델 정의
PyTorch 기반 시계열 예측 모델
"""
import torch
import torch.nn as nn
import numpy as np
from typing import Tuple, Optional
import os
from ..config import settings


class StockLSTM(nn.Module):
    """LSTM 기반 주가 예측 모델"""
    
    def __init__(
        self,
        input_size: int,
        hidden_size: int = None,
        num_layers: int = None,
        dropout: float = 0.2
    ):
        super(StockLSTM, self).__init__()
        
        self.input_size = input_size
        self.hidden_size = hidden_size or settings.LSTM_HIDDEN_SIZE
        self.num_layers = num_layers or settings.LSTM_NUM_LAYERS
        
        # LSTM 레이어
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=self.hidden_size,
            num_layers=self.num_layers,
            batch_first=True,
            dropout=dropout if self.num_layers > 1 else 0
        )
        
        # Fully Connected 레이어
        self.fc1 = nn.Linear(self.hidden_size, 32)
        self.fc2 = nn.Linear(32, 1)
        
        # 활성화 함수
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        순전파
        
        Args:
            x: 입력 텐서 (batch_size, sequence_length, input_size)
        
        Returns:
            예측값 텐서 (batch_size, 1)
        """
        # LSTM 통과
        lstm_out, (h_n, c_n) = self.lstm(x)
        
        # 마지막 타임스텝의 출력 사용
        out = lstm_out[:, -1, :]
        
        # FC 레이어 통과
        out = self.dropout(out)
        out = self.relu(self.fc1(out))
        out = self.fc2(out)
        
        return out


class LSTMTrainer:
    """LSTM 모델 학습기"""
    
    def __init__(self, model: StockLSTM):
        self.model = model
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        
        self.criterion = nn.MSELoss()
        self.optimizer = torch.optim.Adam(
            self.model.parameters(),
            lr=settings.LSTM_LEARNING_RATE
        )
        self.scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.5, patience=10
        )
        
        self.train_losses = []
        self.val_losses = []
    
    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
        epochs: int = None,
        batch_size: int = None
    ) -> dict:
        """
        모델 학습
        
        Args:
            X_train: 학습 입력 데이터
            y_train: 학습 타겟 데이터
            X_val: 검증 입력 데이터 (선택)
            y_val: 검증 타겟 데이터 (선택)
            epochs: 에포크 수
            batch_size: 배치 크기
        
        Returns:
            학습 결과 딕셔너리
        """
        epochs = epochs or settings.LSTM_EPOCHS
        batch_size = batch_size or settings.LSTM_BATCH_SIZE
        
        # 텐서 변환
        X_train_tensor = torch.FloatTensor(X_train).to(self.device)
        y_train_tensor = torch.FloatTensor(y_train).unsqueeze(1).to(self.device)
        
        if X_val is not None and y_val is not None:
            X_val_tensor = torch.FloatTensor(X_val).to(self.device)
            y_val_tensor = torch.FloatTensor(y_val).unsqueeze(1).to(self.device)
        
        # 데이터로더 생성
        train_dataset = torch.utils.data.TensorDataset(X_train_tensor, y_train_tensor)
        train_loader = torch.utils.data.DataLoader(
            train_dataset, batch_size=batch_size, shuffle=True
        )
        
        best_val_loss = float('inf')
        
        for epoch in range(epochs):
            # 학습 모드
            self.model.train()
            epoch_loss = 0
            
            for batch_X, batch_y in train_loader:
                self.optimizer.zero_grad()
                outputs = self.model(batch_X)
                loss = self.criterion(outputs, batch_y)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                self.optimizer.step()
                epoch_loss += loss.item()
            
            avg_train_loss = epoch_loss / len(train_loader)
            self.train_losses.append(avg_train_loss)
            
            # 검증
            if X_val is not None:
                self.model.eval()
                with torch.no_grad():
                    val_outputs = self.model(X_val_tensor)
                    val_loss = self.criterion(val_outputs, y_val_tensor).item()
                    self.val_losses.append(val_loss)
                    self.scheduler.step(val_loss)
                    
                    if val_loss < best_val_loss:
                        best_val_loss = val_loss
            
            # 진행 상황 출력 (10 에포크마다)
            if (epoch + 1) % 10 == 0:
                msg = f"Epoch [{epoch+1}/{epochs}], Train Loss: {avg_train_loss:.6f}"
                if X_val is not None:
                    msg += f", Val Loss: {val_loss:.6f}"
                print(msg)
        
        return {
            "final_train_loss": self.train_losses[-1],
            "final_val_loss": self.val_losses[-1] if self.val_losses else None,
            "best_val_loss": best_val_loss if X_val is not None else None,
            "epochs": epochs
        }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """예측 수행"""
        self.model.eval()
        X_tensor = torch.FloatTensor(X).to(self.device)
        
        with torch.no_grad():
            predictions = self.model(X_tensor)
        
        return predictions.cpu().numpy()
    
    def save_model(self, ticker: str):
        """모델 저장"""
        path = os.path.join(settings.MODEL_SAVE_PATH, f"{ticker}_lstm.pth")
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'input_size': self.model.input_size,
            'hidden_size': self.model.hidden_size,
            'num_layers': self.model.num_layers,
            'train_losses': self.train_losses,
            'val_losses': self.val_losses
        }, path)
        print(f"모델 저장 완료: {path}")
    
    def load_model(self, ticker: str) -> bool:
        """모델 로드"""
        path = os.path.join(settings.MODEL_SAVE_PATH, f"{ticker}_lstm.pth")
        if os.path.exists(path):
            checkpoint = torch.load(path, map_location=self.device)
            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
            self.train_losses = checkpoint.get('train_losses', [])
            self.val_losses = checkpoint.get('val_losses', [])
            print(f"모델 로드 완료: {path}")
            return True
        return False
