# cmd
pipreqs . --force --ignore .venv

echo '
export PYENV_ROOT="$HOME/.pyenv"
export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init --path)"
eval "$(pyenv init -)"
' >> ~/.zprofile
source ~/.zprofile

python -m venv .venv
Window: .venv\Scripts\activate
MacOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

.vscode/launch.json

{
  "version": "0.2.0",
  "configurations": [
      {
          "name": "Debug FastAPI",
          "type": "debugpy",
          "request": "launch",
          "module": "uvicorn",
          "args": [
              "app.main:app", "--reload"
          ],
          "jinja": true,
          "env": {
              "DEBUG": "true"
          }
      }
  ]
}