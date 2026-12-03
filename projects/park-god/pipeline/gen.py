import torch,scipy.io.wavfile as w
from transformers import AutoProcessor, MusicgenForConditionalGeneration
torch.set_num_threads(4)
p=AutoProcessor.from_pretrained("facebook/musicgen-small");m=MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
P={"comic":"playful light comedic Balkan folk tune, pizzicato strings, accordion and clarinet, cheeky bouncy rhythm, instrumental, sitcom underscore",
   "epic":"mock-epic orchestral choir and timpani, dramatic divine thunder, comedic over-the-top, instrumental"}
for k,t in P.items():
  torch.manual_seed(7)
  i=p(text=[t],padding=True,return_tensors="pt")
  a=m.generate(**i,max_new_tokens=1200,do_sample=True,guidance_scale=3)
  w.write(f"{k}.wav",m.config.audio_encoder.sampling_rate,a[0,0].numpy()); print("done",k,flush=True)
