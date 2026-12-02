import { Component } from '@angular/core';

@Component({
  selector: 'app-root',
  standalone: true,
  template: `
    <div class="app">
      <h1>Git Hooks Demo Project</h1>
      <h2>Angular Frontend</h2>

      <p>
        Application Status: <strong>{{ status }}</strong>
      </p>

      <p>Angular application is running successfully!</p>
    </div>
  `,
  styles: [`
    .app {
      text-align: center;
      margin-top: 100px;
      font-family: Arial, sans-serif;
    }

    h1 {
      color: #2563eb;
    }

    h2 {
      color: #333;
    }

    strong {
      color: green;
    }
  `]
})
export class App {
  status = 'Healthy';
}