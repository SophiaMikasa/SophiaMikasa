import os
import tempfile
import unittest

from plagiarism_checker import PlagiarismChecker


class TestPlagiarismChecker(unittest.TestCase):
    """
    论文查重器单元测试类
    """

    def setUp(self):
        """测试前准备"""
        self.checker = PlagiarismChecker()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """测试后清理"""
        # 清理临时文件
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def create_temp_file(self, content, filename="test.txt"):
        """创建临时测试文件"""
        file_path = os.path.join(self.temp_dir, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return file_path

    def test_identical_texts(self):
        """测试完全相同的文本"""
        text = "今天是星期天，天气晴，今天晚上我要去看电影。"
        file1 = self.create_temp_file(text, "orig.txt")
        file2 = self.create_temp_file(text, "copy.txt")

        similarity = self.checker.check_plagiarism(file1, file2)
        self.assertGreater(similarity, 90)  # 应该有很高的相似度

    def test_completely_different_texts(self):
        """测试完全不同的文本"""
        text1 = "今天是星期天，天气晴，今天晚上我要去看电影。"
        text2 = "编程语言有很多种，包括Python、Java、C++等。"
        file1 = self.create_temp_file(text1, "orig.txt")
        file2 = self.create_temp_file(text2, "diff.txt")

        similarity = self.checker.check_plagiarism(file1, file2)
        self.assertLess(similarity, 30)  # 应该有很低的相似度

    def test_partial_similarity(self):
        """测试部分相似的文本"""
        text1 = "今天是星期天，天气晴，今天晚上我要去看电影。"
        text2 = "今天是周天，天气晴朗，我晚上要去看电影。"
        file1 = self.create_temp_file(text1, "orig.txt")
        file2 = self.create_temp_file(text2, "partial.txt")

        similarity = self.checker.check_plagiarism(file1, file2)
        self.assertGreater(similarity, 30)  # 应该有中等相似度
        self.assertLess(similarity, 90)

    def test_empty_file(self):
        """测试空文件异常处理"""
        text1 = "今天是星期天，天气晴，今天晚上我要去看电影。"
        file1 = self.create_temp_file(text1, "orig.txt")
        file2 = self.create_temp_file("", "empty.txt")

        with self.assertRaises(Exception):
            self.checker.check_plagiarism(file1, file2)

    def test_nonexistent_file(self):
        """测试文件不存在异常处理"""
        text1 = "今天是星期天，天气晴，今天晚上我要去看电影。"
        file1 = self.create_temp_file(text1, "orig.txt")
        nonexistent_file = os.path.join(self.temp_dir, "nonexistent.txt")

        with self.assertRaises(Exception):
            self.checker.check_plagiarism(file1, nonexistent_file)

    def test_preprocess_text(self):
        """测试文本预处理功能"""
        text = "今天是星期天，天气晴！今天晚上我要去看电影。"
        words = self.checker.preprocess_text(text)
        self.assertIsInstance(words, list)
        self.assertGreater(len(words), 0)

    def test_generate_ngrams(self):
        """测试n-gram生成"""
        words = ["今天", "是", "星期天"]
        ngrams = self.checker.generate_ngrams(words, 2)
        expected = [("今天", "是"), ("是", "星期天")]
        self.assertEqual(ngrams, expected)

    def test_word_order_change(self):
        """测试词序变化的文本"""
        text1 = "我今天要去看电影"
        text2 = "今天我要去看电影"
        file1 = self.create_temp_file(text1, "orig.txt")
        file2 = self.create_temp_file(text2, "reorder.txt")

        similarity = self.checker.check_plagiarism(file1, file2)
        self.assertGreater(similarity, 45)  # 应该有较高相似度

    def test_synonym_replacement(self):
        """测试同义词替换"""
        text1 = "今天是星期天"
        text2 = "今天是周日"
        file1 = self.create_temp_file(text1, "orig.txt")
        file2 = self.create_temp_file(text2, "synonym.txt")

        similarity = self.checker.check_plagiarism(file1, file2)
        self.assertGreater(similarity, 20)  # 应该有一定相似度

    def test_long_text(self):
        """测试长文本处理"""
        text1 = "今天是星期天，天气晴朗。" * 100
        text2 = "今天是周天，天气很好。" * 100
        file1 = self.create_temp_file(text1, "long1.txt")
        file2 = self.create_temp_file(text2, "long2.txt")

        similarity = self.checker.check_plagiarism(file1, file2)
        self.assertIsInstance(similarity, float)
        self.assertGreaterEqual(similarity, 0)
        self.assertLessEqual(similarity, 100)


if __name__ == "__main__":
    unittest.main()
