import sys

from plagiarism_checker import PlagiarismChecker


def main():
    """
    主函数，处理命令行参数并执行查重
    """
    if len(sys.argv) != 4:
        print("Usage: python main.py [原文文件] [抄袭版论文文件] [答案文件]")
        sys.exit(1)

    orig_file = sys.argv[1]
    plagiarized_file = sys.argv[2]
    output_file = sys.argv[3]

    try:
        # 创建查重器实例
        checker = PlagiarismChecker()

        # 执行查重
        similarity_rate = checker.check_plagiarism(orig_file, plagiarized_file)

        # 输出结果到文件
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"{similarity_rate:.2f}")

        print(f"查重完成，重复率: {similarity_rate:.2f}")

    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
