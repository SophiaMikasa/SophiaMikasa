import os
import re
from collections import Counter
from difflib import SequenceMatcher

import jieba


class PlagiarismChecker:
    """
    论文查重核心算法类
    """

    def __init__(self, ngram_size=3):
        """
        初始化查重器

        Args:
            ngram_size (int): n-gram的大小，默认为3
        """
        self.ngram_size = ngram_size

    def read_file(self, file_path):
        """
        读取文件内容

        Args:
            file_path (str): 文件路径

        Returns:
            str: 文件内容

        Raises:
            FileNotFoundError: 文件不存在
            IOError: 文件读取错误
        """
        """读取文件内容，支持多种编码"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 尝试多种编码，包括二进制检测
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read().strip()
                    if content:  # 如果成功读取到内容
                        return content
            except (UnicodeDecodeError, UnicodeError):
                continue
            except Exception as e:
                if encoding == encodings[-1]:  # 最后一个编码也失败
                    raise OSError(f"无法读取文件 {file_path}: {e}")
                continue
        
        # 如果所有编码都失败，尝试以二进制方式读取并忽略错误
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read().strip()
                return content if content else ""
        except Exception as e:
            raise OSError(f"无法读取文件 {file_path}: {e}")

    def preprocess_text(self, text):
        """
        文本预处理

        Args:
            text (str): 原始文本

        Returns:
            list: 分词后的词语列表
        """
        # 去除标点符号和特殊字符
        text = re.sub(r"[^\w\s]", "", text)
        # 去除多余空格
        text = re.sub(r"\s+", " ", text).strip()
        # 分词
        words = list(jieba.cut(text))
        # 过滤空字符串
        words = [word.strip() for word in words if word.strip()]
        return words

    def generate_ngrams(self, words, n):
        """
        生成n-gram

        Args:
            words (list): 词语列表
            n (int): n-gram大小

        Returns:
            list: n-gram列表
        """
        if len(words) < n:
            return [tuple(words)]
        return [tuple(words[i : i + n]) for i in range(len(words) - n + 1)]

    def calculate_ngram_similarity(self, words1, words2):
        """计算两个词语列表的n-gram相似度
        
        Args:
            words1 (list): 第一个文本的词语列表
            words2 (list): 第二个文本的词语列表
            
        Returns:
            float: n-gram相似度 (0.0-1.0)
        """
        if not words1 and not words2:
            return 1.0  # 两个空列表完全相同
        if not words1 or not words2:
            return 0.0  # 一个空一个非空
        
        ngrams1 = set(self.generate_ngrams(words1, self.ngram_size))
        ngrams2 = set(self.generate_ngrams(words2, self.ngram_size))
        
        if not ngrams1 and not ngrams2:
            return 1.0
        if not ngrams1 or not ngrams2:
            return 0.0
        
        intersection = len(ngrams1.intersection(ngrams2))
        union = len(ngrams1.union(ngrams2))
        
        return intersection / union if union > 0 else 0.0

    def calculate_sequence_similarity(self, text1, text2):
        """
        计算序列相似度（基于编辑距离）

        Args:
            text1 (str): 文本1
            text2 (str): 文本2

        Returns:
            float: 相似度分数 (0-1)
        """
        return SequenceMatcher(None, text1, text2).ratio()

    def calculate_word_overlap(self, words1, words2):
        """
        计算词语重叠率

        Args:
            words1 (list): 文本1的词语列表
            words2 (list): 文本2的词语列表

        Returns:
            float: 重叠率 (0-1)
        """
        if not words1 or not words2:
            return 0.0

        set1 = set(words1)
        set2 = set(words2)

        intersection = len(set1 & set2)
        union = len(set1 | set2)

        if union == 0:
            return 0.0

        return intersection / union

    def check_plagiarism(self, orig_file, plagiarized_file):
        """
        执行查重检测

        Args:
            orig_file (str): 原文文件路径
            plagiarized_file (str): 抄袭版文件路径

        Returns:
            float: 重复率 (0-100)

        Raises:
            Exception: 各种可能的错误
        """
        try:
            # 读取文件
            orig_text = self.read_file(orig_file)
            plagiarized_text = self.read_file(plagiarized_file)

            # 文本预处理
            orig_words = self.preprocess_text(orig_text)
            plagiarized_words = self.preprocess_text(plagiarized_text)

            if not orig_words or not plagiarized_words:
                return 0.0

            # 计算多种相似度指标
            ngram_similarity = self.calculate_ngram_similarity(
                orig_words, plagiarized_words
            )
            sequence_similarity = self.calculate_sequence_similarity(
                orig_text, plagiarized_text
            )
            word_overlap = self.calculate_word_overlap(orig_words, plagiarized_words)

            # 综合相似度计算（加权平均）
            # n-gram相似度权重较高，因为它能更好地捕捉局部相似性
            final_similarity = (
                ngram_similarity * 0.5 + sequence_similarity * 0.3 + word_overlap * 0.2
            )

            # 转换为百分比
            return final_similarity * 100

        except Exception as e:
            raise Exception(f"查重过程中发生错误: {e}")
