#!/usr/bin/env python
"""
性能分析脚本
用于分析论文查重系统的性能瓶颈
"""

import cProfile
import os
import pstats
import time

from plagiarism_checker import PlagiarismChecker


def detailed_performance_test():
    """详细的性能测试"""
    checker = PlagiarismChecker()

    print("=" * 60)
    print("论文查重系统性能分析")
    print("=" * 60)

    # 测试用例
    test_files = [("examples/orig.txt", "examples/orig_add.txt", "示例文件测试")]

    for orig_file, plagiarism_file, description in test_files:
        if os.path.exists(orig_file) and os.path.exists(plagiarism_file):
            print(f"\n测试: {description}")
            print(f"原文件: {orig_file}")
            print(f"对比文件: {plagiarism_file}")

            # 记录开始时间
            start_time = time.time()

            # 执行查重
            similarity = checker.check_plagiarism(orig_file, plagiarism_file)

            # 记录结束时间
            end_time = time.time()

            print(f"相似度: {similarity:.2f}%")
            print(f"执行时间: {end_time - start_time:.4f}秒")
            print("-" * 40)
        else:
            print(f"警告: 测试文件不存在 - {description}")


def run_profiler():
    """运行性能分析器"""
    print("\n开始性能分析...")

    # 使用cProfile分析性能
    profiler = cProfile.Profile()
    profiler.enable()

    # 执行性能测试
    detailed_performance_test()

    profiler.disable()

    # 保存分析结果
    profiler.dump_stats("detailed_profile.prof")

    # 分析结果
    print("\n=" * 60)
    print("性能分析结果")
    print("=" * 60)

    stats = pstats.Stats("detailed_profile.prof")

    print("\n按累计时间排序的前10个函数:")
    stats.sort_stats("cumulative").print_stats(10)

    print("\n按单次调用时间排序的前10个函数:")
    stats.sort_stats("time").print_stats(10)

    print("\n按调用次数排序的前10个函数:")
    stats.sort_stats("calls").print_stats(10)


def analyze_memory_usage():
    """分析内存使用情况"""
    import tracemalloc

    print("\n=" * 60)
    print("内存使用分析")
    print("=" * 60)

    # 开始内存跟踪
    tracemalloc.start()

    # 执行测试
    checker = PlagiarismChecker()
    if os.path.exists("examples/orig.txt") and os.path.exists("examples/orig_add.txt"):
        similarity = checker.check_plagiarism(
            "examples/orig.txt", "examples/orig_add.txt"
        )
        print(f"查重结果: {similarity:.2f}%")

    # 获取内存使用情况
    current, peak = tracemalloc.get_traced_memory()
    print(f"当前内存使用: {current / 1024 / 1024:.2f} MB")
    print(f"峰值内存使用: {peak / 1024 / 1024:.2f} MB")

    # 停止内存跟踪
    tracemalloc.stop()


if __name__ == "__main__":
    # 运行性能分析
    run_profiler()

    # 运行内存分析
    analyze_memory_usage()

    print("\n性能分析完成！")
    print("详细报告已保存到 detailed_profile.prof")
    print("\n建议的性能优化方向:")
    print("1. 检查jieba分词的性能")
    print("2. 优化N-gram生成算法")
    print("3. 改进相似度计算方法")
    print("4. 考虑缓存机制")
