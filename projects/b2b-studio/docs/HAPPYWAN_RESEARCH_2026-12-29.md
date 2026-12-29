# HappyWan: can we use it? (checked 29 Dec 2026)
Owner's question: can we deploy it on Vast, and how is it prompted? Earlier note: `AI_FILM_TUTORIALS_LEARNINGS_PART2_2026-12-25.md`, section 4.

## Answer
**Not on Vast.** Alibaba has published no weights, code or licence [1][2]. Checked again today: the Wan-AI account on Hugging Face has nothing newer in this line than Wan 2.2, and the one upload called "happywan" (another user) is an empty repository. Any "HappyWan download" is not from Alibaba. It runs only on Alibaba's servers or at resellers.
**Usable through Alibaba's paid API**, if the owner lifts the "Vast only" rule for a test. Not run by us yet: every quality statement below comes from others.

## Facts from the maker
| | |
|---|---|
| Length, size | 2 to 45 s, 24 fps, 480p to 1080p; 4K and HDR only in `happywan-prime` [3] |
| Inputs | up to 50 pictures, 10 videos, 10 sounds; prompt up to 25,000 characters [3] |
| Modes | text; first and/or last picture; references; edit; extend; bridge clips [3][4] |
| Rule | first/last picture mode cannot be mixed with references; in reference mode the prompt may say "use @Image1 as the first frame" [3][4] |
| Sound | made by default, same price without: send `audio: false` (our films get our own music) [3] |
| Seed | no seed parameter is documented, so a take cannot be repeated [3] |
| Region | Frankfurt exists (`eu-central-1`), listed with "Global" service scope, so work may be computed outside the EU [3][5] |
| Files | result link lives 24 hours: download at once [3] |

**Price per second of film, Frankfurt [5]:** 480p $0.041, **720p $0.083, 1080p $0.165**. Prime 1080p $0.254, 4K $0.466. Reference videos are billed too; failed requests are free. Ten seconds: 720p $0.83, 1080p $1.65. Our four LTX landings (12 s at 1088p) cost about $1.2 of credit including start-up and one dead machine.

## How good
- Blind votes, picture to video, Artificial Analysis, read 29 Dec [6]: silent list: Kling 4.5 Preview 1194, **HappyWan 1185 (second)**, Muse Video 2 1182. With sound: **fifth, 1184**. LTX-2.5 Pro stands 42nd with sound. These are tests of 10 s clips by general viewers, not of dragons.
- One tester, one take per scene: water, fire, smoke good; crowds and fine camera moves drift [7]. Resellers and testers sell access: weigh accordingly.

## Terms
- API inputs and outputs are not used for training without consent; kept up to 30 days, blocked content up to 2 years [8].
- **Trap: clips from the console trial may not be used commercially or shown to anyone** [9]. Only paid API output is a candidate for our films.
- No separate licence for HappyWan output was found. Before a client film: read the service agreement or ask counsel.
- H3 material, client pictures and people's faces do not go there.

## Prompting, from the official guide [4]
1. **Order:** overview, then what each picture is for, then overall setup, then shots. Say what to keep and what to ignore from each picture.
2. **Shots with times** ("Shot 1 (0:00-0:03.5)"), no gaps. Too little action in a shot: the model invents; too much: it rushes.
3. **Each shot:** where the camera stands, what happens, how it is filmed. One camera move with a start, a path and an end.
4. **Key action = move + direction + speed and force + reaction.** Weight comes from what gives way: knees, dust, stones, a shaking wall. Describe one or two key moves; keep the rest brief.
5. **Keep direction over the cut:** the next shot opens in the position and direction where the last one ended.
6. **Fixed anchors for place:** walls, towers. Start, path, end, new facing.
7. **Realism:** name the light source and what it hits, matte surfaces, one or two texture details. Go easy on "8K", "hyper-realistic", "cinematic".
8. **Several keyframes:** "Use @Image1-@Image7 as keyframes".
9. **Grey 3D guide video** (they call it clay render): simple blocks for path, camera and cuts, pictures for the look. Their own warning matches our failed dragon preview: a figure with limbs belongs in it only when its movement is complete, otherwise the result is stiff.
10. Alibaba offers two prompt skills (`happywan-pe-en`, `happywan-clay-render-en`). Not installed: needs review and the owner's yes.

**Already useful for LTX, free:** 1, 4, 5, 6 and 7. Rule 5 is exactly the fault in rough edit 2 (leaves left, lands facing right).

## Proposed test
`render/studio_box/hero_test/HAPPYWAN_dragon_test.txt`: dive, turn and landing in one 10 s request from the owner's four pictures. Two takes at 720p: $1.65. Pass only if: the Kale stays the Kale in all three shots, one direction, no hanging, neck and wings keep their form. Checked at 8 pictures per second against rough edit 2.
Needs: the owner's yes to a hosted service and to sending these four pictures to Alibaba, an Alibaba Cloud account with a payment method, and an API key placed in the secure form, never in chat.

## Sources
1. Oakgen, "What Is HappyWan?" (rechecked 10 Dec 2026). https://oakgen.ai/blog/is-happywan-open-source
2. Startup Fortune. https://startupfortune.com/alibabas-happywan-makes-45-second-ai-videos-in-one-pass-but-keeps-its-weights-closed/
3. Alibaba Cloud, API reference (26 Dec 2026). https://www.alibabacloud.com/help/en/model-studio/happywan-video-generation-api-reference
4. Alibaba Cloud, prompt guide (11 Dec 2026). https://www.alibabacloud.com/help/en/model-studio/happywan-video-generation-prompt-guide
5. Alibaba Cloud, model prices. https://www.alibabacloud.com/help/en/model-studio/model-pricing
6. Artificial Analysis, image to video. https://artificialanalysis.ai/video/leaderboard/image-to-video
7. ImagineArt test. https://www.imagine.art/insights/what-is-happywan
8. Alibaba Cloud, data retention policy. https://www.alibabacloud.com/help/en/model-studio/data-retention-policy
9. Alibaba Cloud, service-specific terms. https://help.aliyun.com/en/model-studio/bailian-service-notes
