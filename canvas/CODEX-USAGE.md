# 无限画布 × Codex 使用说明

## 结论

Codex 不能直接调用 Muse 的 AI 短剧无限画布。

画布是 Muse 里的一个 Space（aiduan-ju-wu-xian-hua-bu），它的操作（生成分镜、续写、生成参考图、拖动节点等）只能由 Muse 通过画布自带的操作来执行，Codex 没有接口可以直接调用它。

## 能用的办法：用 GitHub 当中间层，Muse 当中转

1. 画布里的项目，由 Muse 生成 / 编辑。
2. Muse 把画布项目导出成 .md / .json，放到这个仓库的 canvas/ 目录下。
3. Codex 在本地 clone/pull 后，直接读、改这些 .md / .json 文件（剧本、分镜、台词、运镜、提示词）。
4. Codex 改完 push 到 GitHub，告诉 Muse，Muse 再把改动同步回画布。

## 当前状态（2026-12-30）

- 画布里还没有项目（listprojects 为空）。
- 先在 Muse 里让画布生成一个短剧项目，Muse 会把它的分镜数据同步到 canvas/ 目录，Codex 才能真正用起来。

## Codex 在本地怎么用

```
git pull
ls canvas/
```

读 canvas/ 下的剧本文件，按里面的分镜、台词、提示词去做视频、剪辑、生成。改动后：

```
git add canvas/
git commit -m "更新分镜"
git push
```

然后在 Muse 里说一声，让 Muse 把改动同步回画布。
