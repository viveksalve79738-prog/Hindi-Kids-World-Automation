# Hindi Kids World Automation

This repository generates child-friendly Hindi Shorts for review.

## Content categories
- Original moral stories
- ABC, colours and counting
- Animal facts
- Simple nature and science learning

## Schedule
GitHub Actions runs twice daily:
- 09:00 IST
- 18:00 IST

Each scheduled run generates one video. A manual run generates two videos.

## No API key
The workflow uses Python, Pillow, Edge TTS and FFmpeg. No YouTube Data API key or paid video-generation API is used. Edge TTS needs internet access.

## Download videos
1. Open the Actions tab.
2. Open the latest successful `Generate Hindi Kids Shorts` run.
3. Download the ZIP under Artifacts.
4. Review the videos before uploading them.

Videos are NOT uploaded automatically. Automatic publishing requires YouTube account authorization and extra setup.

## Important
- This starter uses locally generated illustrated text cards, not AI cartoon footage.
- Check Hindi pronunciation and factual accuracy before publishing.
- Set the correct Made for Kids audience setting in YouTube Studio when the content is directed to children.
- Do not include children's names, faces, or private information.
- Artifacts are retained for 7 days.
