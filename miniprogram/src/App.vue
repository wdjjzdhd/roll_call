<script setup lang="ts">
import { onLaunch } from '@dcloudio/uni-app'
onLaunch(() => console.info('知行 MindStep 小程序启动'))
</script>

<style>
page { min-height: 100%; color: #282320; background: #f7f4ef; font-family: "PingFang SC", "Microsoft YaHei", sans-serif; }
view, text, button, input, textarea { box-sizing: border-box; }
button::after { border: 0; }
.page { min-height: 100vh; padding: 32rpx 28rpx 60rpx; }
.safe-top { height: 34rpx; }
.card { padding: 30rpx; border: 1rpx solid #e9e1d7; border-radius: 22rpx; background: #fffdf9; box-shadow: 0 12rpx 34rpx rgba(79, 50, 31, .05); }
.section-title { display: block; margin-bottom: 22rpx; font-family: serif; font-size: 32rpx; font-weight: 700; }
.muted { color: #8b827c; font-size: 24rpx; }
.primary-btn { height: 88rpx; display: flex; align-items: center; justify-content: center; border-radius: 16rpx; color: #fff; background: linear-gradient(135deg, #ad2930, #86171d); font-size: 28rpx; font-weight: 600; box-shadow: 0 12rpx 25rpx rgba(145, 25, 31, .2); }
.primary-btn[disabled] { color: #b8aea8; background: #e7e1db; box-shadow: none; }
.ghost-btn { height: 76rpx; display: flex; align-items: center; justify-content: center; border: 1rpx solid #dccbc0; border-radius: 14rpx; color: #8f1c22; background: #fffaf5; font-size: 26rpx; }
.field { margin-bottom: 28rpx; }.field-label { display: block; margin-bottom: 13rpx; color: #514945; font-size: 25rpx; font-weight: 600; }.field-input { width: 100%; height: 86rpx; padding: 0 24rpx; border: 1rpx solid #ded6cd; border-radius: 14rpx; background: #fff; font-size: 27rpx; }.field-textarea { width: 100%; min-height: 260rpx; padding: 22rpx 24rpx; border: 1rpx solid #ded6cd; border-radius: 14rpx; background: #fff; font-size: 27rpx; line-height: 1.7; }
.tag { display: inline-flex; align-items: center; padding: 7rpx 15rpx; border-radius: 999rpx; font-size: 21rpx; }.tag.pending { color: #946211; background: #fff3d7; }.tag.approved { color: #247255; background: #e3f4ec; }.tag.rejected { color: #a7252b; background: #fbe7e7; }
.empty { padding: 70rpx 20rpx; color: #aaa09a; text-align: center; font-size: 25rpx; }
</style>
